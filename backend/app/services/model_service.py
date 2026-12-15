"""Model Registry service connecting database registry tables with MLflow Model Registry."""
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.app.core.logging import logger
from backend.app.database.models import (
    ActivityLog,
    ExperimentRun,
    ModelVersion,
    RegisteredModel,
)
from backend.app.database.schemas import RegisterModelRequest
from backend.app.mlflow.model_registry import (
    register_run_model_in_mlflow,
    transition_mlflow_model_stage,
)
from backend.app.utils.helpers import serialize_registered_model


def list_registered_models(db: Session, search: Optional[str] = None) -> List[Dict[str, Any]]:
    query = db.query(RegisteredModel).options(joinedload(RegisteredModel.versions))
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (RegisteredModel.name.ilike(pattern))
            | (RegisteredModel.description.ilike(pattern))
        )
    models = query.order_by(RegisteredModel.updated_at.desc()).all()
    return [serialize_registered_model(m) for m in models]


def get_registered_model(db: Session, model_name: str) -> Dict[str, Any]:
    model = (
        db.query(RegisteredModel)
        .options(joinedload(RegisteredModel.versions))
        .filter(RegisteredModel.name == model_name)
        .first()
    )
    if not model:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Registered model '{model_name}' not found.",
        )
    return serialize_registered_model(model)


def register_model_from_run(
    db: Session, payload: RegisterModelRequest, user_id: Optional[int] = None
) -> Dict[str, Any]:
    run = (
        db.query(ExperimentRun)
        .options(joinedload(ExperimentRun.experiment))
        .filter(ExperimentRun.run_id == payload.run_id)
        .first()
    )
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run '{payload.run_id}' not found.",
        )

    mlflow_res = register_run_model_in_mlflow(
        run_id=run.run_id,
        model_name=payload.model_name,
        model_uri=run.model_uri,
        stage=payload.stage,
        description=payload.description or f"Registered from {run.algorithm} run {run.run_id}",
    )

    reg_model = db.query(RegisteredModel).filter(RegisteredModel.name == payload.model_name).first()
    task_type = run.experiment.task_type if run.experiment else "classification"

    if not reg_model:
        reg_model = RegisteredModel(
            name=payload.model_name,
            description=payload.description or f"Registered {task_type} model",
            task_type=task_type,
            latest_version=1,
            best_metric_name=run.primary_metric_name,
            best_metric_value=run.primary_metric_value,
        )
        db.add(reg_model)
        db.flush()
        next_version = 1
    else:
        existing_versions = [v.version for v in reg_model.versions]
        next_version = max(existing_versions, default=0) + 1
        reg_model.latest_version = next_version
        if payload.description:
            reg_model.description = payload.description
        if run.primary_metric_value is not None and (
            reg_model.best_metric_value is None
            or run.primary_metric_value > reg_model.best_metric_value
        ):
            reg_model.best_metric_name = run.primary_metric_name
            reg_model.best_metric_value = run.primary_metric_value

    mv = ModelVersion(
        registered_model_id=reg_model.id,
        version=next_version,
        run_db_id=run.id,
        mlflow_run_id=run.run_id,
        stage=payload.stage,
        status=mlflow_res.get("status", "READY"),
        algorithm=run.algorithm,
        accuracy_or_score=run.primary_metric_value,
        metric_name=run.primary_metric_name,
        source_uri=mlflow_res.get("source_uri") or run.model_uri,
        description=payload.description or f"Trained on {run.dataset_name}",
    )
    db.add(mv)
    db.add(
        ActivityLog(
            user_id=user_id,
            action="MODEL_REGISTERED",
            entity_type="model",
            entity_id=payload.model_name,
            details=f"Registered '{payload.model_name}' v{next_version} ({payload.stage}) from run {run.run_id}.",
            status="success",
        )
    )
    db.commit()
    logger.info(f"Registered model '{payload.model_name}' v{next_version} (stage={payload.stage})")

    return get_registered_model(db, payload.model_name)


def update_model_stage(
    db: Session, model_name: str, version: int, stage: str, user_id: Optional[int] = None
) -> Dict[str, Any]:
    reg_model = (
        db.query(RegisteredModel)
        .options(joinedload(RegisteredModel.versions))
        .filter(RegisteredModel.name == model_name)
        .first()
    )
    if not reg_model:
        raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found.")

    target_mv = next((v for v in reg_model.versions if v.version == version), None)
    if not target_mv:
        raise HTTPException(status_code=404, detail=f"Version v{version} of '{model_name}' not found.")

    transition_mlflow_model_stage(model_name, version, stage)
    target_mv.stage = stage
    db.add(
        ActivityLog(
            user_id=user_id,
            action="MODEL_STAGE_UPDATED",
            entity_type="model",
            entity_id=model_name,
            details=f"Transitioned '{model_name}' v{version} to stage '{stage}'.",
            status="success",
        )
    )
    db.commit()
    return get_registered_model(db, model_name)
