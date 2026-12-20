from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.analytics import compute_dashboard_summary
from app.services.gemini_service import gemini_status
from app.config import get_settings

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    summary = compute_dashboard_summary(db)
    settings = get_settings()
    summary["system"] = {
        "database_backend": settings.db_backend,
        "gemini": gemini_status(),
    }
    return summary
