from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Doctor, Lead, Provider
from app.schemas import LeadCreate, LeadResponse, LeadUpdate, LEAD_STATUSES
from app.services.scoring import (
    CRITERIA_CONFIG,
    calculate_lead_score,
    infer_scoring_inputs_from_provider,
)
from app.services.gemini_service import explain_lead_score

router = APIRouter(prefix="/api/leads", tags=["Leads"])


def _serialize_lead(l: Lead) -> dict:
    return {
        "id": l.id,
        "provider_id": l.provider_id,
        "provider_name": l.provider.provider_name if l.provider else "Unknown",
        "provider_city": l.provider.city if l.provider else "Unknown",
        "provider_type": l.provider.provider_type if l.provider else "Other",
        "provider_specializations": l.provider.specializations if l.provider else "Unknown",
        "doctor_id": l.doctor_id,
        "doctor_name": l.doctor.full_name if l.doctor else None,
        "doctor_role": l.doctor.role_title if l.doctor else None,
        "lead_status": l.lead_status,
        "priority_score": float(l.priority_score),
        "priority_category": l.priority_category,
        "scoring_inputs": l.scoring_inputs or {},
        "score_breakdown": l.score_breakdown or {},
        "missing_info": l.missing_info or [],
        "score_explanation": l.score_explanation or "",
        "ai_explanation": l.ai_explanation,
        "assigned_notes": l.assigned_notes or "",
        "last_contact_date": l.last_contact_date,
        "next_follow_up_date": l.next_follow_up_date,
        "is_demo": bool(l.is_demo),
        "created_at": l.created_at,
        "updated_at": l.updated_at,
    }


@router.get("/scoring-config")
def get_scoring_config():
    """Return the transparent criteria and weights used by the Python scoring engine."""
    return {
        "max_score": 100,
        "stages": list(LEAD_STATUSES),
        "disclaimer": (
            "Experimental business prioritization framework (not a clinical suitability assessment). "
            "Missing ('unknown') inputs are never penalized as negative evidence."
        ),
        "criteria": {
            k: {
                "label": v["label"],
                "max_points": v["max_points"],
                "options": [
                    {"value": opt_key, "points": opt_val[0], "description": opt_val[1]}
                    for opt_key, opt_val in v["options"].items()
                ],
            }
            for k, v in CRITERIA_CONFIG.items()
        },
    }


@router.get("", response_model=List[LeadResponse])
def list_leads(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Lead)
    if status and status != "All":
        query = query.filter(Lead.lead_status == status)
    if priority and priority != "All":
        query = query.filter(Lead.priority_category == priority)
    leads = query.order_by(Lead.priority_score.desc(), Lead.updated_at.desc()).all()
    return [_serialize_lead(l) for l in leads]


@router.post("", response_model=LeadResponse, status_code=201)
def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
    provider = db.query(Provider).filter(Provider.id == payload.provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")

    if payload.doctor_id is not None:
        doc = db.query(Doctor).filter(Doctor.id == payload.doctor_id).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Associated doctor not found")

    inputs = payload.scoring_inputs or infer_scoring_inputs_from_provider(provider)
    score, category, breakdown, missing_info, explanation = calculate_lead_score(inputs)

    lead = Lead(
        provider_id=provider.id,
        doctor_id=payload.doctor_id,
        lead_status=payload.lead_status,
        priority_score=score,
        priority_category=category,
        scoring_inputs=inputs.model_dump(),
        score_breakdown=breakdown,
        missing_info=missing_info,
        score_explanation=explanation,
        assigned_notes=payload.assigned_notes or "",
        last_contact_date=payload.last_contact_date,
        next_follow_up_date=payload.next_follow_up_date,
        is_demo=bool(payload.is_demo or provider.is_demo),
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return _serialize_lead(lead)


@router.get("/{lead_id}", response_model=LeadResponse)
def get_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return _serialize_lead(lead)


@router.put("/{lead_id}", response_model=LeadResponse)
def update_lead(lead_id: int, payload: LeadUpdate, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    updates = payload.model_dump(exclude_unset=True)
    if "doctor_id" in updates and updates["doctor_id"] is not None:
        doc = db.query(Doctor).filter(Doctor.id == updates["doctor_id"]).first()
        if not doc:
            raise HTTPException(status_code=404, detail="Associated doctor not found")

    if "scoring_inputs" in updates and updates["scoring_inputs"] is not None:
        score, category, breakdown, missing_info, explanation = calculate_lead_score(payload.scoring_inputs)
        lead.priority_score = score
        lead.priority_category = category
        lead.scoring_inputs = payload.scoring_inputs.model_dump()
        lead.score_breakdown = breakdown
        lead.missing_info = missing_info
        lead.score_explanation = explanation
        updates.pop("scoring_inputs")

    for k, v in updates.items():
        setattr(lead, k, v)

    db.commit()
    db.refresh(lead)
    return _serialize_lead(lead)


@router.post("/{lead_id}/explain", response_model=LeadResponse)
def generate_lead_explanation(lead_id: int, db: Session = Depends(get_db)):
    """Generate an optional Gemini narrative explanation without altering the Python numerical score."""
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")

    res = explain_lead_score(
        provider_name=lead.provider.provider_name if lead.provider else "Unknown",
        priority_score=float(lead.priority_score),
        category=lead.priority_category,
        breakdown=lead.score_breakdown or {},
        missing_info=lead.missing_info or [],
    )
    prefix = "[Gemini Explanation] " if res["is_ai_generated"] else "[Deterministic Explanation — Gemini unavailable] "
    lead.ai_explanation = prefix + res["explanation"]
    db.commit()
    db.refresh(lead)
    return _serialize_lead(lead)


@router.delete("/{lead_id}")
def delete_lead(lead_id: int, db: Session = Depends(get_db)):
    lead = db.query(Lead).filter(Lead.id == lead_id).first()
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    db.delete(lead)
    db.commit()
    return {"deleted": True, "id": lead_id}
