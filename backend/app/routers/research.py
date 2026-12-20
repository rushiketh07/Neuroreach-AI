from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Provider, ProviderResearch
from app.schemas import ProviderResearchResponse
from app.services.gemini_service import analyze_provider

router = APIRouter(prefix="/api/research", tags=["AI Research"])


def _serialize_research(r: ProviderResearch, provider_name: Optional[str] = None) -> dict:
    return {
        "id": r.id,
        "provider_id": r.provider_id,
        "provider_name": provider_name or (r.provider.provider_name if r.provider else "Unknown"),
        "research_date": r.research_date,
        "model_used": r.model_used,
        "is_ai_generated": bool(r.is_ai_generated),
        "provider_overview": r.provider_overview,
        "identified_specializations": r.identified_specializations or [],
        "relevant_departments": r.relevant_departments or [],
        "brain_health_relevance": r.brain_health_relevance,
        "partnership_considerations": r.partnership_considerations,
        "missing_information": r.missing_information or [],
        "suggested_next_steps": r.suggested_next_steps or [],
        "verified_facts": r.verified_facts or [],
        "assumptions_and_hypotheses": r.assumptions_and_hypotheses or [],
        "raw_json": r.raw_json or {},
        "disclaimer": r.disclaimer,
        "is_demo": bool(r.is_demo),
        "created_at": r.created_at,
    }


@router.get("", response_model=List[ProviderResearchResponse])
def list_research_reports(
    provider_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(ProviderResearch)
    if provider_id is not None:
        query = query.filter(ProviderResearch.provider_id == provider_id)
    rows = query.order_by(ProviderResearch.research_date.desc()).all()
    return [_serialize_research(r) for r in rows]


@router.get("/{research_id}", response_model=ProviderResearchResponse)
def get_research_report(research_id: int, db: Session = Depends(get_db)):
    r = db.query(ProviderResearch).filter(ProviderResearch.id == research_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Research report not found")
    return _serialize_research(r)


@router.post("/analyze/{provider_id}", response_model=ProviderResearchResponse, status_code=201)
def run_provider_research(provider_id: int, db: Session = Depends(get_db)):
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")

    result = analyze_provider(provider)
    research_dt = datetime.fromisoformat(result["research_date"])

    report = ProviderResearch(
        provider_id=provider.id,
        research_date=research_dt,
        model_used=result["model_used"],
        is_ai_generated=result["is_ai_generated"],
        provider_overview=result["provider_overview"],
        identified_specializations=result["identified_specializations"],
        relevant_departments=result["relevant_departments"],
        brain_health_relevance=result["brain_health_relevance"],
        partnership_considerations=result["partnership_considerations"],
        missing_information=result["missing_information"],
        suggested_next_steps=result["suggested_next_steps"],
        verified_facts=result["verified_facts"],
        assumptions_and_hypotheses=result["assumptions_and_hypotheses"],
        raw_json={**result["raw_json"], "fallback_reason": result.get("fallback_reason")},
        disclaimer=result["disclaimer"],
        is_demo=bool(provider.is_demo),
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return _serialize_research(report, provider_name=provider.provider_name)


@router.delete("/{research_id}")
def delete_research_report(research_id: int, db: Session = Depends(get_db)):
    r = db.query(ProviderResearch).filter(ProviderResearch.id == research_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Research report not found")
    db.delete(r)
    db.commit()
    return {"deleted": True, "id": research_id}
