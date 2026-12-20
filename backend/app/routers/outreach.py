from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Outreach
from app.schemas import (
    OutreachGenerateRequest,
    OutreachGenerateResponse,
    OutreachResponse,
    OutreachSaveRequest,
    OutreachUpdateRequest,
)
from app.services.gemini_service import generate_outreach_draft

router = APIRouter(prefix="/api/outreach", tags=["Outreach"])


@router.post("/generate", response_model=OutreachGenerateResponse)
def generate_outreach(payload: OutreachGenerateRequest):
    result = generate_outreach_draft(
        recipient_name=payload.recipient_name,
        provider_name=payload.provider_name,
        specialty=payload.specialty,
        channel=payload.channel,
        purpose=payload.purpose,
        verified_context=payload.verified_context or "",
        variation_seed=payload.variation_seed or 0,
    )
    return result


@router.get("", response_model=List[OutreachResponse])
def list_outreach(
    channel: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(Outreach)
    if channel and channel != "All":
        query = query.filter(Outreach.channel == channel)
    if status and status != "All":
        query = query.filter(Outreach.status == status)
    return query.order_by(Outreach.created_at.desc()).all()


@router.post("", response_model=OutreachResponse, status_code=201)
def save_outreach(payload: OutreachSaveRequest, db: Session = Depends(get_db)):
    row = Outreach(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.put("/{outreach_id}", response_model=OutreachResponse)
def update_outreach(outreach_id: int, payload: OutreachUpdateRequest, db: Session = Depends(get_db)):
    row = db.query(Outreach).filter(Outreach.id == outreach_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Outreach record not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(row, k, v)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/{outreach_id}")
def delete_outreach(outreach_id: int, db: Session = Depends(get_db)):
    row = db.query(Outreach).filter(Outreach.id == outreach_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Outreach record not found")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": outreach_id}
