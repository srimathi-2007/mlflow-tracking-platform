"""System monitoring, MLflow connectivity status, and execution logs endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from backend.app.core.config import settings
from backend.app.core.logging import get_recent_logs
from backend.app.database.connection import get_db
from backend.app.database.models import ActivityLog, ExperimentRun
from backend.app.mlflow.mlflow_client import check_mlflow_server

router = APIRouter(prefix="/api/monitoring", tags=["Monitoring"])


@router.get("/status")
def monitoring_status(db: Session = Depends(get_db)):
    mlflow_status = check_mlflow_server()
    runs = db.query(ExperimentRun).options(joinedload(ExperimentRun.experiment)).order_by(ExperimentRun.started_at.desc()).all()

    running = [r for r in runs if r.status == "RUNNING"]
    completed = [r for r in runs if r.status == "FINISHED"]
    failed = [r for r in runs if r.status == "FAILED"]

    return {
        "api_status": "healthy",
        "database_connected": True,
        "database_backend": "sqlite" if settings.DATABASE_URL.startswith("sqlite") else "postgresql",
        "mlflow": mlflow_status,
        "counts": {
            "running": len(running),
            "completed": len(completed),
            "failed": len(failed),
            "total": len(runs),
        },
        "recent_runs": [
            {
                "run_id": r.run_id,
                "run_name": r.run_name,
                "experiment_name": r.experiment.name if r.experiment else "",
                "algorithm": r.algorithm,
                "status": r.status,
                "execution_time": r.execution_time,
                "started_at": r.started_at,
                "ended_at": r.ended_at,
            }
            for r in runs[:25]
        ],
    }


@router.get("/logs")
def monitoring_logs(
    limit: int = Query(default=100, ge=1, le=500),
    level: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    system_logs = get_recent_logs(limit=limit, level=level)
    activity_logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(limit).all()
    error_activities = [
        {
            "id": a.id,
            "action": a.action,
            "details": a.details,
            "status": a.status,
            "created_at": a.created_at,
        }
        for a in activity_logs
        if a.status == "failed"
    ]
    return {
        "system_logs": system_logs,
        "activity_logs": [
            {
                "id": a.id,
                "action": a.action,
                "entity_type": a.entity_type,
                "entity_id": a.entity_id,
                "details": a.details,
                "status": a.status,
                "created_at": a.created_at,
            }
            for a in activity_logs
        ],
        "error_logs": error_activities,
    }
