"""Shared serialization and formatting helpers."""
import json
from typing import Any, Dict
from backend.app.database.models import Experiment, ExperimentRun, RegisteredModel


def safe_json_loads(raw: str, default: Any) -> Any:
    if not raw:
        return default
    try:
        return json.loads(raw)
    except Exception:
        return default


def serialize_experiment(exp: Experiment) -> Dict[str, Any]:
    runs = exp.runs or []
    best_metric_name = None
    best_metric_value = None
    if runs:
        scored = [r for r in runs if r.primary_metric_value is not None]
        if scored:
            best_run = max(scored, key=lambda r: r.primary_metric_value)
            best_metric_name = best_run.primary_metric_name
            best_metric_value = best_run.primary_metric_value

    return {
        "id": exp.id,
        "mlflow_experiment_id": exp.mlflow_experiment_id,
        "name": exp.name,
        "description": exp.description or "",
        "task_type": exp.task_type,
        "status": exp.status,
        "tags": safe_json_loads(exp.tags, {}),
        "run_count": len(runs),
        "best_metric_name": best_metric_name,
        "best_metric_value": best_metric_value,
        "created_at": exp.created_at,
        "updated_at": exp.updated_at,
    }


def serialize_run(run: ExperimentRun) -> Dict[str, Any]:
    return {
        "id": run.id,
        "run_id": run.run_id,
        "experiment_id": run.experiment_id,
        "experiment_name": run.experiment.name if run.experiment else None,
        "run_name": run.run_name,
        "algorithm": run.algorithm,
        "dataset_name": run.dataset_name,
        "status": run.status,
        "execution_time": run.execution_time,
        "primary_metric_name": run.primary_metric_name,
        "primary_metric_value": run.primary_metric_value,
        "parameters": {p.key: p.value for p in (run.parameters or [])},
        "metrics": {m.key: m.value for m in (run.metrics or [])},
        "tags": safe_json_loads(run.tags, {}),
        "logs": run.logs or "",
        "model_uri": run.model_uri,
        "artifact_uri": run.artifact_uri,
        "started_at": run.started_at,
        "ended_at": run.ended_at,
    }


def serialize_registered_model(model: RegisteredModel) -> Dict[str, Any]:
    versions = sorted(model.versions or [], key=lambda v: v.version, reverse=True)
    return {
        "id": model.id,
        "name": model.name,
        "description": model.description or "",
        "task_type": model.task_type,
        "latest_version": model.latest_version,
        "best_metric_name": model.best_metric_name,
        "best_metric_value": model.best_metric_value,
        "versions": [
            {
                "id": v.id,
                "version": v.version,
                "mlflow_run_id": v.mlflow_run_id,
                "stage": v.stage,
                "status": v.status,
                "algorithm": v.algorithm,
                "accuracy_or_score": v.accuracy_or_score,
                "metric_name": v.metric_name,
                "source_uri": v.source_uri,
                "description": v.description or "",
                "created_at": v.created_at,
            }
            for v in versions
        ],
        "created_at": model.created_at,
        "updated_at": model.updated_at,
    }
