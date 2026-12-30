import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.database import SessionLocal, init_db
from app.routers import dashboard, doctors, experiments, leads, outreach, providers, research
from app.seed import seed_database
from app.services.gemini_service import gemini_status

settings = get_settings()


def _resolve_frontend_dist() -> Path | None:
    env_dir = os.environ.get("FRONTEND_DIST_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir))
    # Docker unified container layout: /app/frontend_dist
    candidates.append(Path(__file__).resolve().parents[1] / "frontend_dist")
    # Local monorepo layout: <repo>/frontend/dist
    candidates.append(Path(__file__).resolve().parents[2] / "frontend" / "dist")
    for c in candidates:
        if c.is_dir() and (c / "index.html").is_file():
            return c.resolve()
    return None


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


@app.get("/api")
def api_root():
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


# Serve the built React SPA when present (unified single-URL local & cloud deployment)
FRONTEND_DIST = _resolve_frontend_dist()
if FRONTEND_DIST:
    assets_dir = FRONTEND_DIST / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        # Never swallow API/OpenAPI routes into index.html
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="API endpoint not found")
        if full_path:
            candidate = (FRONTEND_DIST / full_path).resolve()
            if candidate.is_relative_to(FRONTEND_DIST) and candidate.is_file():
                return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_DIST / "index.html"))
else:
    @app.get("/")
    def root():
        return {
            "name": "NeuroReach AI API",
            "version": "1.0.0",
            "docs": "/docs",
            "note": "Frontend build not found. Run `npm --prefix frontend run build` to serve the UI from this URL.",
            "disclaimer": "Independent prototype. Not an official Marbles Health product.",
        }
