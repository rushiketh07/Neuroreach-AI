from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.routers import dashboard, doctors, experiments, leads, outreach, providers, research
from app.seed import seed_database
from app.services.gemini_service import gemini_status

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    if settings.seed_demo_data:
        db = SessionLocal()
        try:
            seed_database(db)
        finally:
            db.close()
    yield


app = FastAPI(
    title="NeuroReach AI API",
    description=(
        "Lightweight healthcare market intelligence & doctor acquisition MVP API. "
        "Disclaimer: Independent portfolio prototype — not an official Marbles Health product "
        "and does not provide clinical recommendations."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(providers.router)
app.include_router(doctors.router)
app.include_router(research.router)
app.include_router(leads.router)
app.include_router(outreach.router)
app.include_router(experiments.router)


@app.get("/")
def root():
    return {
        "name": "NeuroReach AI API",
        "version": "1.0.0",
        "docs": "/docs",
        "disclaimer": "Independent prototype. Not an official Marbles Health product.",
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "database_backend": settings.db_backend,
        "gemini": gemini_status(),
    }
