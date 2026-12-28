"""Training execution, run persistence, and run comparison service."""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload

from backend.app.core.logging import logger
from backend.app.database.models import (
    ActivityLog,
    Artifact,
    Dataset,
    ExperimentRun,
    Metric,
    Parameter,
)
from backend.app.database.schemas import (
    ClassificationTrainRequest,
    ClusteringTrainRequest,
    LeadScoringTrainRequest,
    RegressionTrainRequest,
)
from backend.app.mlflow.experiment_tracker import get_tracking_uri_for_training
from backend.app.services.experiment_service import get_or_create_experiment_record
from backend.app.utils.helpers import serialize_run


def _resolve_dataset_csv(db: Session, dataset_id: Optional[int]) -> Optional[str]:
    if dataset_id is None:
        return None
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} not found.")
    return ds.file_path


def _persist_run_results(
    db: Session,
    experiment_db_id: int,
    run_results: List[Dict[str, Any]],
    task_type: str,
    user_id: Optional[int] = None,
) -> List[Dict[str, Any]]:
    saved_runs: List[Dict[str, Any]] = []

    for res in run_results:
        run_obj = ExperimentRun(
            run_id=res["run_id"],
            experiment_id=experiment_db_id,
            run_name=res["run_name"],
            algorithm=res["algorithm"],
            dataset_name=res["dataset_name"],
            status=res["status"],
            execution_time=res["execution_time"],
            primary_metric_name=res["primary_metric_name"],
            primary_metric_value=res["primary_metric_value"],
            tags=json.dumps(res["tags"]),
            logs=res["logs"],
            model_uri=res["model_uri"],
            artifact_uri=res["artifact_uri"],
            started_at=res["started_at"],
            ended_at=res["ended_at"],
        )
        db.add(run_obj)
        db.flush()

        for k, v in res["parameters"].items():
            db.add(Parameter(run_db_id=run_obj.id, key=str(k), value=str(v)))

        for k, v in res["metrics"].items():
            db.add(Metric(run_db_id=run_obj.id, key=str(k), value=float(v), step=0))

        # Persist artifact metadata for saved joblib model and diagnostics report
        for artifact_key, artifact_type in [
            ("saved_model_path", "model"),
            ("diagnostics_path", "evaluation"),
            ("feature_plot_path", "plot"),
            ("scored_csv_path", "scored_csv"),
        ]:
            path_str = res.get(artifact_key)
            if path_str and Path(path_str).exists():
                p = Path(path_str)
                db.add(
                    Artifact(
                        run_db_id=run_obj.id,
                        mlflow_run_id=res["run_id"],
                        name=p.name,
                        artifact_type=artifact_type,
                        file_path=str(p),
                        storage_uri=res.get("artifact_uri") or str(p),
                        file_size_bytes=p.stat().st_size,
                    )
                )

        db.add(
            ActivityLog(
                user_id=user_id,
                action=f"RUN_COMPLETED_{task_type.upper()}",
                entity_type="run",
                entity_id=res["run_id"],
                details=(
                    f"Trained {res['algorithm']} on {res['dataset_name']} "
                    f"({res['primary_metric_name']}={res['primary_metric_value']:.4f})."
                ),
                status="success",
            )
        )
        db.commit()

        loaded = (
            db.query(ExperimentRun)
            .options(
                joinedload(ExperimentRun.experiment),
                joinedload(ExperimentRun.parameters),
                joinedload(ExperimentRun.metrics),
            )
            .filter(ExperimentRun.id == run_obj.id)
            .first()
        )
        saved_runs.append(serialize_run(loaded))

    return saved_runs


def execute_classification_training(
    db: Session, payload: ClassificationTrainRequest, user_id: Optional[int] = None
) -> Dict[str, Any]:
    from ml_models.experiments.experiment_01_classification import run_classification_experiment

    exp = get_or_create_experiment_record(
        db, payload.experiment_id, payload.experiment_name, "classification", user_id
    )
    csv_path = _resolve_dataset_csv(db, payload.dataset_id)
    tracking_uri = get_tracking_uri_for_training()

    try:
        results = run_classification_experiment(
            tracking_uri=tracking_uri,
            experiment_name=exp.name,
            algorithms=payload.algorithms,
            test_size=payload.test_size,
            random_state=payload.random_state,
            max_iter=payload.max_iter,
            n_estimators=payload.n_estimators,
            max_depth=payload.max_depth,
            csv_path=csv_path,
        )
        saved_runs = _persist_run_results(db, exp.id, results, "classification", user_id)
        exp.updated_at = datetime.now(timezone.utc)
        db.commit()
        best = max(saved_runs, key=lambda r: r["primary_metric_value"] or 0.0) if saved_runs else None
        logger.info(f"Classification training completed: {len(saved_runs)} runs logged.")
        return {"experiment_id": exp.id, "experiment_name": exp.name, "runs": saved_runs, "best_run": best}
    except Exception as exc:
        logger.error(f"Classification training failed: {exc}")
        db.add(
            ActivityLog(
                user_id=user_id,
                action="RUN_FAILED_CLASSIFICATION",
                entity_type="experiment",
                entity_id=str(exp.id),
                details=f"Classification training error: {exc}",
                status="failed",
            )
        )
        db.commit()
        raise HTTPException(status_code=500, detail=f"Classification training failed: {exc}")


def execute_regression_training(
    db: Session, payload: RegressionTrainRequest, user_id: Optional[int] = None
) -> Dict[str, Any]:
    from ml_models.experiments.experiment_02_regression import run_regression_experiment

    exp = get_or_create_experiment_record(
        db, payload.experiment_id, payload.experiment_name, "regression", user_id
    )
    csv_path = _resolve_dataset_csv(db, payload.dataset_id)
    tracking_uri = get_tracking_uri_for_training()

    try:
        results = run_regression_experiment(
            tracking_uri=tracking_uri,
            experiment_name=exp.name,
            algorithms=payload.algorithms,
            test_size=payload.test_size,
            random_state=payload.random_state,
            n_estimators=payload.n_estimators,
            max_depth=payload.max_depth,
            csv_path=csv_path,
        )
        saved_runs = _persist_run_results(db, exp.id, results, "regression", user_id)
        exp.updated_at = datetime.now(timezone.utc)
        db.commit()
        best = max(saved_runs, key=lambda r: r["primary_metric_value"] or float("-inf")) if saved_runs else None
        logger.info(f"Regression training completed: {len(saved_runs)} runs logged.")
        return {"experiment_id": exp.id, "experiment_name": exp.name, "runs": saved_runs, "best_run": best}
    except Exception as exc:
        logger.error(f"Regression training failed: {exc}")
        db.add(
            ActivityLog(
                user_id=user_id,
                action="RUN_FAILED_REGRESSION",
                entity_type="experiment",
                entity_id=str(exp.id),
                details=f"Regression training error: {exc}",
                status="failed",
            )
        )
        db.commit()
        raise HTTPException(status_code=500, detail=f"Regression training failed: {exc}")


def execute_clustering_training(
    db: Session, payload: ClusteringTrainRequest, user_id: Optional[int] = None
) -> Dict[str, Any]:
    from ml_models.experiments.experiment_03_clustering import run_clustering_experiment

    exp = get_or_create_experiment_record(
        db, payload.experiment_id, payload.experiment_name, "clustering", user_id
    )
    csv_path = _resolve_dataset_csv(db, payload.dataset_id)
    tracking_uri = get_tracking_uri_for_training()

    try:
        results = run_clustering_experiment(
            tracking_uri=tracking_uri,
            experiment_name=exp.name,
            n_clusters=payload.n_clusters,
            n_samples=payload.n_samples,
            n_features=payload.n_features,
            random_state=payload.random_state,
            max_iter=payload.max_iter,
            csv_path=csv_path,
        )
        saved_runs = _persist_run_results(db, exp.id, results, "clustering", user_id)
        exp.updated_at = datetime.now(timezone.utc)
        db.commit()
        best = saved_runs[0] if saved_runs else None
        logger.info(f"Clustering training completed: {len(saved_runs)} runs logged.")
        return {"experiment_id": exp.id, "experiment_name": exp.name, "runs": saved_runs, "best_run": best}
    except Exception as exc:
        logger.error(f"Clustering training failed: {exc}")
        db.add(
            ActivityLog(
                user_id=user_id,
                action="RUN_FAILED_CLUSTERING",
                entity_type="experiment",
                entity_id=str(exp.id),
                details=f"Clustering training error: {exc}",
                status="failed",
            )
        )
        db.commit()
        raise HTTPException(status_code=500, detail=f"Clustering training failed: {exc}")


def execute_lead_scoring_training(
    db: Session, payload: LeadScoringTrainRequest, user_id: Optional[int] = None
) -> Dict[str, Any]:
    from ml_models.experiments.experiment_04_lead_scoring import run_lead_scoring_experiment

    exp = get_or_create_experiment_record(
        db, payload.experiment_id, payload.experiment_name, "classification", user_id
    )
    csv_path = _resolve_dataset_csv(db, payload.dataset_id)
    tracking_uri = get_tracking_uri_for_training()

    try:
        results = run_lead_scoring_experiment(
            tracking_uri=tracking_uri,
            experiment_name=exp.name,
            algorithms=payload.algorithms,
            test_size=payload.test_size,
            random_state=payload.random_state,
            n_estimators=payload.n_estimators,
            max_depth=payload.max_depth,
            csv_path=csv_path,
        )
        saved_runs = _persist_run_results(db, exp.id, results, "lead_scoring", user_id)
        exp.updated_at = datetime.now(timezone.utc)
        db.commit()
        best = max(saved_runs, key=lambda r: r["primary_metric_value"] or 0.0) if saved_runs else None
        logger.info(f"CRM Lead Scoring training completed: {len(saved_runs)} runs logged.")
        return {"experiment_id": exp.id, "experiment_name": exp.name, "runs": saved_runs, "best_run": best}
    except Exception as exc:
        logger.error(f"CRM Lead Scoring training failed: {exc}")
        db.add(
            ActivityLog(
                user_id=user_id,
                action="RUN_FAILED_LEAD_SCORING",
                entity_type="experiment",
                entity_id=str(exp.id),
                details=f"Lead scoring training error: {exc}",
                status="failed",
            )
        )
        db.commit()
        raise HTTPException(status_code=500, detail=f"Lead scoring training failed: {exc}")


def list_runs(
    db: Session,
    experiment_id: Optional[int] = None,
    status_filter: Optional[str] = None,
    search: Optional[str] = None,
    limit: int = 100,
) -> List[Dict[str, Any]]:
    query = db.query(ExperimentRun).options(
        joinedload(ExperimentRun.experiment),
        joinedload(ExperimentRun.parameters),
        joinedload(ExperimentRun.metrics),
    )
    if experiment_id is not None:
        query = query.filter(ExperimentRun.experiment_id == experiment_id)
    if status_filter and status_filter != "all":
        query = query.filter(ExperimentRun.status == status_filter)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            (ExperimentRun.run_name.ilike(pattern))
            | (ExperimentRun.algorithm.ilike(pattern))
            | (ExperimentRun.run_id.ilike(pattern))
        )
    runs = query.order_by(ExperimentRun.started_at.desc()).limit(limit).all()
    return [serialize_run(r) for r in runs]


def get_run_by_run_id(db: Session, run_id: str) -> Dict[str, Any]:
    run = (
        db.query(ExperimentRun)
        .options(
            joinedload(ExperimentRun.experiment),
            joinedload(ExperimentRun.parameters),
            joinedload(ExperimentRun.metrics),
            joinedload(ExperimentRun.artifacts),
        )
        .filter(ExperimentRun.run_id == run_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Run '{run_id}' not found.")

    data = serialize_run(run)
    data["artifacts"] = [
        {
            "id": a.id,
            "name": a.name,
            "artifact_type": a.artifact_type,
            "file_path": a.file_path,
            "storage_uri": a.storage_uri,
            "file_size_bytes": a.file_size_bytes,
            "created_at": a.created_at,
        }
        for a in (run.artifacts or [])
    ]
    return data


def compare_runs(db: Session, run_ids: List[str]) -> Dict[str, Any]:
    runs = (
        db.query(ExperimentRun)
        .options(
            joinedload(ExperimentRun.experiment),
            joinedload(ExperimentRun.parameters),
            joinedload(ExperimentRun.metrics),
        )
        .filter(ExperimentRun.run_id.in_(run_ids))
        .all()
    )
    if len(runs) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least 2 valid runs are required for comparison.",
        )

    serialized = [serialize_run(r) for r in runs]

    # Collect all parameter keys and highlight differences
    all_param_keys = sorted({k for r in serialized for k in r["parameters"].keys()})
    parameter_diffs = []
    for key in all_param_keys:
        values = [r["parameters"].get(key, "—") for r in serialized]
        parameter_diffs.append(
            {
                "parameter": key,
                "values": {r["run_id"]: r["parameters"].get(key, "—") for r in serialized},
                "is_different": len(set(values)) > 1,
            }
        )

    all_metric_keys = sorted({k for r in serialized for k in r["metrics"].keys()})
    scored = [r for r in serialized if r["primary_metric_value"] is not None]
    best_run = max(scored, key=lambda r: r["primary_metric_value"]) if scored else serialized[0]

    return {
        "runs": serialized,
        "metric_keys": all_metric_keys,
        "parameter_diffs": parameter_diffs,
        "best_run_id": best_run["run_id"],
        "best_algorithm": best_run["algorithm"],
        "best_metric_name": best_run["primary_metric_name"],
        "best_metric_value": best_run["primary_metric_value"],
    }
