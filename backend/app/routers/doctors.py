from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Doctor
from app.schemas import DoctorCreate, DoctorResponse, DoctorUpdate

router = APIRouter(prefix="/api/doctors", tags=["Doctors"])


@router.get("", response_model=List[DoctorResponse])
def list_doctors(provider_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    query = db.query(Doctor)
    if provider_id is not None:
        query = query.filter(Doctor.provider_id == provider_id)
    return query.order_by(Doctor.created_at.desc()).all()


@router.post("", response_model=DoctorResponse, status_code=201)
def create_doctor(payload: DoctorCreate, db: Session = Depends(get_db)):
    doc = Doctor(**payload.model_dump())
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return doc


@router.put("/{doctor_id}", response_model=DoctorResponse)
def update_doctor(doctor_id: int, payload: DoctorUpdate, db: Session = Depends(get_db)):
    doc = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor record not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(doc, k, v)
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{doctor_id}")
def delete_doctor(doctor_id: int, db: Session = Depends(get_db)):
    doc = db.query(Doctor).filter(Doctor.id == doctor_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Doctor record not found")
    db.delete(doc)
    db.commit()
    return {"deleted": True, "id": doctor_id}
