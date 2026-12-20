from datetime import date, datetime, timezone
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Experiment, ExperimentResult
from app.schemas import (
    ExperimentCreate,
    ExperimentResponse,
    ExperimentResultCreate,
    ExperimentResultResponse,
    ExperimentResultUpdate,
    ExperimentUpdate,
)
from app.services.analytics import compute_experiment_totals, enrich_experiment_result
from app.services.gemini_service import analyze_experiment_results

router = APIRouter(prefix="/api/experiments", tags=["GTM Experiments"])


def _serialize_experiment(exp: Experiment) -> dict:
    enriched_results = [enrich_experiment_result(r) for r in sorted(exp.results, key=lambda x: x.id)]
    return {
        "id": exp.id,
        "name": exp.name,
        "hypothesis": exp.hypothesis,
        "target_audience": exp.target_audience,
        "channel": exp.channel,
        "status": exp.status,
        "start_date": exp.start_date,
        "end_date": exp.end_date,
        "notes": exp.notes or "",
        "ai_analysis": exp.ai_analysis,
        "ai_analysis_date": exp.ai_analysis_date,
        "is_demo": bool(exp.is_demo),
        "created_at": exp.created_at,
        "updated_at": exp.updated_at,
        "results": enriched_results,
        "totals": compute_experiment_totals(exp.results),
    }


@router.get("", response_model=List[ExperimentResponse])
def list_experiments(db: Session = Depends(get_db)):
    exps = db.query(Experiment).order_by(Experiment.created_at.desc()).all()
    return [_serialize_experiment(e) for e in exps]


@router.post("", response_model=ExperimentResponse, status_code=201)
def create_experiment(payload: ExperimentCreate, db: Session = Depends(get_db)):
    exp = Experiment(
        name=payload.name,
        hypothesis=payload.hypothesis,
        target_audience=payload.target_audience,
        channel=payload.channel,
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        notes=payload.notes or "",
        is_demo=bool(payload.is_demo),
    )
    db.add(exp)
    db.flush()

    if payload.variants:
        for v in payload.variants:
            db.add(
                ExperimentResult(
                    experiment_id=exp.id,
                    variant_label=v.variant_label,
                    variant_description=v.variant_description,
                    messages_sent=v.messages_sent,
                    responses=v.responses,
                    positive_responses=v.positive_responses,
                    meetings_scheduled=v.meetings_scheduled,
                    recorded_date=v.recorded_date or date.today(),
                    notes=v.notes or "",
                    is_demo=bool(v.is_demo or exp.is_demo),
                )
            )
    db.commit()
    db.refresh(exp)
    return _serialize_experiment(exp)


@router.get("/{experiment_id}", response_model=ExperimentResponse)
def get_experiment(experiment_id: int, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return _serialize_experiment(exp)


@router.put("/{experiment_id}", response_model=ExperimentResponse)
def update_experiment(experiment_id: int, payload: ExperimentUpdate, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(exp, k, v)
    db.commit()
    db.refresh(exp)
    return _serialize_experiment(exp)


@router.delete("/{experiment_id}")
def delete_experiment(experiment_id: int, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    db.delete(exp)
    db.commit()
    return {"deleted": True, "id": experiment_id}


@router.post("/{experiment_id}/results", response_model=ExperimentResultResponse, status_code=201)
def add_experiment_result(experiment_id: int, payload: ExperimentResultCreate, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    r = ExperimentResult(
        experiment_id=exp.id,
        variant_label=payload.variant_label,
        variant_description=payload.variant_description,
        messages_sent=payload.messages_sent,
        responses=payload.responses,
        positive_responses=payload.positive_responses,
        meetings_scheduled=payload.meetings_scheduled,
        recorded_date=payload.recorded_date or date.today(),
        notes=payload.notes or "",
        is_demo=bool(payload.is_demo or exp.is_demo),
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return enrich_experiment_result(r)


@router.put("/results/{result_id}", response_model=ExperimentResultResponse)
def update_experiment_result(result_id: int, payload: ExperimentResultUpdate, db: Session = Depends(get_db)):
    r = db.query(ExperimentResult).filter(ExperimentResult.id == result_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Experiment result not found")
    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(r, k, v)
    # Cross-field validation after merging updates
    if r.responses > r.messages_sent:
        raise HTTPException(status_code=422, detail="Responses cannot exceed messages sent.")
    if r.positive_responses > r.responses:
        raise HTTPException(status_code=422, detail="Positive responses cannot exceed total responses.")
    if r.meetings_scheduled > r.messages_sent:
        raise HTTPException(status_code=422, detail="Meetings scheduled cannot exceed messages sent.")
    db.commit()
    db.refresh(r)
    return enrich_experiment_result(r)


@router.delete("/results/{result_id}")
def delete_experiment_result(result_id: int, db: Session = Depends(get_db)):
    r = db.query(ExperimentResult).filter(ExperimentResult.id == result_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Experiment result not found")
    db.delete(r)
    db.commit()
    return {"deleted": True, "id": result_id}


@router.post("/{experiment_id}/analyze", response_model=ExperimentResponse)
def analyze_experiment(experiment_id: int, db: Session = Depends(get_db)):
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    enriched = [enrich_experiment_result(r) for r in exp.results]
    # Convert date fields to string for JSON serialization inside prompt
    prompt_friendly = [
        {
            "variant_label": v["variant_label"],
            "variant_description": v["variant_description"],
            "messages_sent": v["messages_sent"],
            "responses": v["responses"],
            "positive_responses": v["positive_responses"],
            "meetings_scheduled": v["meetings_scheduled"],
            "response_rate": v["response_rate"],
            "positive_response_rate": v["positive_response_rate"],
            "meeting_conversion_rate": v["meeting_conversion_rate"],
        }
        for v in enriched
    ]
    analysis = analyze_experiment_results(exp, prompt_friendly)
    exp.ai_analysis = analysis
    exp.ai_analysis_date = datetime.now(timezone.utc)
    db.commit()
    db.refresh(exp)
    return _serialize_experiment(exp)
