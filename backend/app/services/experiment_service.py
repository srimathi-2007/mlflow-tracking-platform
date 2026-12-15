"""Experiment CRUD and orchestration service."""
import json
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.app.core.logging import logger
from backend.app.database.models import ActivityLog, Experiment, ExperimentRun
from backend.app.database.schemas import ExperimentCreate
from backend.app.mlflow.experiment_tracker import (
    create_or_get_mlflow_experiment,
    delete_mlflow_experiment,
)
from backend.app.utils.helpers import serialize_experiment, serialize_run


def list_experiments(
    db: Session,
    search: Optional[str] = None,
    task_type: Optional[str] = None,
    status_filter: Optional[str] = None,
) -> List[Dict[str, Any]]:
    query = db.query(Experiment).options(joinedload(Experiment.runs))
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (Experiment.name.ilike(pattern)) | (Experiment.description.ilike(pattern))
        )
    if task_type and task_type != "all":
        query = query.filter(Experiment.task_type == task_type)
    if status_filter and status_filter != "all":
        query = query.filter(Experiment.status == status_filter)

    experiments = query.order_by(Experiment.updated_at.desc()).all()
    return [serialize_experiment(exp) for exp in experiments]


def create_experiment(
    db: Session, payload: ExperimentCreate, owner_id: Optional[int] = None
) -> Dict[str, Any]:
    existing = db.query(Experiment).filter(Experiment.name == payload.name).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Experiment '{payload.name}' already exists.",
        )

    mlflow_exp_id = create_or_get_mlflow_experiment(
        name=payload.name,
        tags={"task_type": payload.task_type, **(payload.tags or {})},
    )

    experiment = Experiment(
        mlflow_experiment_id=mlflow_exp_id,
        name=payload.name,
        description=payload.description or "",
        task_type=payload.task_type,
        status="active",
        tags=json.dumps(payload.tags or {}),
        owner_id=owner_id,
    )
    db.add(experiment)
    db.commit()
    db.refresh(experiment)

    db.add(
        ActivityLog(
            user_id=owner_id,
            action="EXPERIMENT_CREATED",
            entity_type="experiment",
            entity_id=str(experiment.id),
            details=f"Created {payload.task_type} experiment '{payload.name}' (MLflow ID: {mlflow_exp_id}).",
            status="success",
        )
    )
    db.commit()
    logger.info(f"Created experiment '{payload.name}' (id={experiment.id}, mlflow_id={mlflow_exp_id})")
    return serialize_experiment(experiment)


def get_or_create_experiment_record(
    db: Session,
    experiment_id: Optional[int],
    experiment_name: str,
    task_type: str,
    owner_id: Optional[int] = None,
) -> Experiment:
    if experiment_id is not None:
        exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
        if not exp:
            raise HTTPException(status_code=404, detail=f"Experiment ID {experiment_id} not found.")
        return exp

    exp = db.query(Experiment).filter(Experiment.name == experiment_name).first()
    if exp:
        return exp

    mlflow_exp_id = create_or_get_mlflow_experiment(
        name=experiment_name, tags={"task_type": task_type}
    )
    exp = Experiment(
        mlflow_experiment_id=mlflow_exp_id,
        name=experiment_name,
        description=f"Automated {task_type} experiment tracked via MLflow.",
        task_type=task_type,
        status="active",
        tags=json.dumps({"task_type": task_type}),
        owner_id=owner_id,
    )
    db.add(exp)
    db.commit()
    db.refresh(exp)
    return exp


def get_experiment_details(db: Session, experiment_id: int) -> Dict[str, Any]:
    exp = (
        db.query(Experiment)
        .options(joinedload(Experiment.runs).joinedload(ExperimentRun.parameters))
        .options(joinedload(Experiment.runs).joinedload(ExperimentRun.metrics))
        .filter(Experiment.id == experiment_id)
        .first()
    )
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment {experiment_id} not found.",
        )

    serialized = serialize_experiment(exp)
    runs = sorted(exp.runs or [], key=lambda r: r.started_at, reverse=True)
    serialized_runs = [serialize_run(r) for r in runs]

    best_run = None
    scored = [r for r in serialized_runs if r["primary_metric_value"] is not None]
    if scored:
        best_run = max(scored, key=lambda r: r["primary_metric_value"])

    return {
        **serialized,
        "runs": serialized_runs,
        "best_run": best_run,
    }


def delete_experiment(db: Session, experiment_id: int, user_id: Optional[int] = None) -> Dict[str, str]:
    exp = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not exp:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment {experiment_id} not found.",
        )

    exp_name = exp.name
    if exp.mlflow_experiment_id:
        delete_mlflow_experiment(exp.mlflow_experiment_id)

    db.delete(exp)
    db.add(
        ActivityLog(
            user_id=user_id,
            action="EXPERIMENT_DELETED",
            entity_type="experiment",
            entity_id=str(experiment_id),
            details=f"Deleted experiment '{exp_name}'.",
            status="success",
        )
    )
    db.commit()
    logger.info(f"Deleted experiment '{exp_name}' (id={experiment_id})")
    return {"message": f"Experiment '{exp_name}' deleted successfully."}
