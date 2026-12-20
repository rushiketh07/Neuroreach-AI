from typing import List, Optional
from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Lead, Provider, ProviderResearch
from app.schemas import ProviderCreate, ProviderResponse, ProviderUpdate
from app.services.csv_utils import export_providers_to_csv, parse_providers_csv

router = APIRouter(prefix="/api/providers", tags=["Providers"])


def _serialize_provider(p: Provider, db: Session) -> dict:
    lead_count = db.query(Lead).filter(Lead.provider_id == p.id).count()
    research_count = db.query(ProviderResearch).filter(ProviderResearch.provider_id == p.id).count()
    return {
        "id": p.id,
        "provider_name": p.provider_name,
        "provider_type": p.provider_type,
        "city": p.city,
        "locality": p.locality,
        "specializations": p.specializations,
        "website": p.website,
        "contact_details": p.contact_details,
        "source_url": p.source_url,
        "verification_status": p.verification_status,
        "research_notes": p.research_notes or "",
        "is_demo": bool(p.is_demo),
        "created_at": p.created_at,
        "updated_at": p.updated_at,
        "lead_count": lead_count,
        "research_count": research_count,
    }


def _apply_filters(query, search: Optional[str], city: Optional[str], specialty: Optional[str], provider_type: Optional[str]):
    if search and search.strip():
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Provider.provider_name.ilike(term),
                Provider.locality.ilike(term),
                Provider.research_notes.ilike(term),
            )
        )
    if city and city.strip() and city != "All":
        query = query.filter(Provider.city.ilike(f"%{city.strip()}%"))
    if specialty and specialty.strip() and specialty != "All":
        query = query.filter(Provider.specializations.ilike(f"%{specialty.strip()}%"))
    if provider_type and provider_type.strip() and provider_type != "All":
        query = query.filter(Provider.provider_type == provider_type.strip())
    return query


@router.get("/meta/filters")
def get_filter_options(db: Session = Depends(get_db)):
    providers = db.query(Provider).all()
    cities = sorted({p.city for p in providers if p.city})
    types = sorted({p.provider_type for p in providers if p.provider_type})
    specs = set()
    for p in providers:
        for s in (p.specializations or "").split(","):
            st = s.strip()
            if st and st.lower() != "unknown":
                specs.add(st)
    return {
        "cities": cities,
        "provider_types": types,
        "specialties": sorted(specs),
    }


@router.get("/export/csv")
def export_providers_csv(
    search: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    specialty: Optional[str] = Query(None),
    provider_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = _apply_filters(db.query(Provider), search, city, specialty, provider_type)
    providers = query.order_by(Provider.provider_name.asc()).all()
    csv_content = export_providers_to_csv(providers)
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=neuroreach_providers_export.csv"},
    )


@router.post("/import/csv")
async def import_providers_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a valid .csv file.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")
    records, errors = parse_providers_csv(content)
    if not records and errors:
        raise HTTPException(status_code=400, detail={"message": "CSV import failed", "errors": errors})

    created_count = 0
    for rec in records:
        p = Provider(**rec)
        db.add(p)
        created_count += 1
    db.commit()

    return {
        "imported_count": created_count,
        "skipped_count": len(errors),
        "errors": errors,
    }


@router.get("", response_model=List[ProviderResponse])
def list_providers(
    search: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    specialty: Optional[str] = Query(None),
    provider_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = _apply_filters(db.query(Provider), search, city, specialty, provider_type)
    providers = query.order_by(Provider.created_at.desc()).all()
    return [_serialize_provider(p, db) for p in providers]


@router.post("", response_model=ProviderResponse, status_code=201)
def create_provider(payload: ProviderCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    if data.get("verification_status") == "Illustrative Demo":
        data["is_demo"] = True
    provider = Provider(**data)
    db.add(provider)
    db.commit()
    db.refresh(provider)
    return _serialize_provider(provider, db)


@router.get("/{provider_id}", response_model=ProviderResponse)
def get_provider(provider_id: int, db: Session = Depends(get_db)):
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return _serialize_provider(provider, db)


@router.put("/{provider_id}", response_model=ProviderResponse)
def update_provider(provider_id: int, payload: ProviderUpdate, db: Session = Depends(get_db)):
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    updates = payload.model_dump(exclude_unset=True)
    for k, v in updates.items():
        setattr(provider, k, v)
    db.commit()
    db.refresh(provider)
    return _serialize_provider(provider, db)


@router.delete("/{provider_id}")
def delete_provider(provider_id: int, db: Session = Depends(get_db)):
    provider = db.query(Provider).filter(Provider.id == provider_id).first()
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    name = provider.provider_name
    db.delete(provider)
    db.commit()
    return {"deleted": True, "id": provider_id, "provider_name": name}
