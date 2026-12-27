"""FastAPI application entry point for MLflow Experiment Tracking Platform."""
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.api.routes import (
    analytics,
    artifacts,
    auth,
    dashboard,
    datasets,
    experiments,
    metrics,
    models,
    monitoring,
    registry,
    reports,
    runs,
)
from backend.app.core.config import BASE_DIR, settings
from backend.app.core.logging import logger
from backend.app.database.connection import SessionLocal
from backend.app.database.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database schema and seed default user/datasets on startup."""
    db = SessionLocal()
    try:
        seed_database(db)
        logger.info("FastAPI startup complete: database ready.")
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Centralized MLOps platform for tracking, comparing, and registering MLflow experiments.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_origin_regex=r"https?://.*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(experiments.router)
app.include_router(runs.router)
app.include_router(metrics.router)
app.include_router(models.router)
app.include_router(registry.router)
app.include_router(datasets.router)
app.include_router(artifacts.router)
app.include_router(analytics.router)
app.include_router(reports.router)
app.include_router(monitoring.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}


@app.get("/api", tags=["Health"])
def api_info():
    return {
        "name": settings.APP_NAME,
        "status": "online",
        "docs_url": "/docs",
        "mlflow_tracking_uri": settings.MLFLOW_TRACKING_URI,
    }


FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"

if FRONTEND_DIST_DIR.exists():
    assets_dir = FRONTEND_DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            raise HTTPException(status_code=404, detail="API endpoint not found")
        candidate = (FRONTEND_DIST_DIR / full_path).resolve()
        if full_path and candidate.is_file() and FRONTEND_DIST_DIR.resolve() in candidate.parents:
            return FileResponse(str(candidate))
        return FileResponse(str(FRONTEND_DIST_DIR / "index.html"))
else:
    @app.get("/", tags=["Health"])
    def root():
        return {
            "name": settings.APP_NAME,
            "status": "online",
            "docs_url": "/docs",
            "mlflow_tracking_uri": settings.MLFLOW_TRACKING_URI,
        }
