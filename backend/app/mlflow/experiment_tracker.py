"""MLflow experiment and run lifecycle wrapper."""
from typing import Any, Dict, List, Optional
import mlflow

from backend.app.mlflow.mlflow_client import get_effective_tracking_uri, get_mlflow_client


def create_or_get_mlflow_experiment(name: str, tags: Optional[Dict[str, str]] = None) -> str:
    """Create an experiment in MLflow or return its existing experiment_id."""
    client = get_mlflow_client()
    existing = client.get_experiment_by_name(name)
    if existing:
        if existing.lifecycle_stage == "deleted":
            client.restore_experiment(existing.experiment_id)
        return existing.experiment_id
    return client.create_experiment(name=name, tags=tags or {})


def list_mlflow_experiments() -> List[Dict[str, Any]]:
    """Retrieve active experiments from MLflow Tracking Store."""
    client = get_mlflow_client()
    experiments = client.search_experiments()
    return [
        {
            "experiment_id": exp.experiment_id,
            "name": exp.name,
            "artifact_location": exp.artifact_location,
            "lifecycle_stage": exp.lifecycle_stage,
            "tags": dict(exp.tags or {}),
        }
        for exp in experiments
    ]


def get_mlflow_run_details(run_id: str) -> Optional[Dict[str, Any]]:
    """Fetch a run's parameters, metrics, tags, and artifacts directly from MLflow."""
    client = get_mlflow_client()
    try:
        run = client.get_run(run_id)
    except Exception:
        return None
    artifacts = [a.path for a in client.list_artifacts(run_id)]
    return {
        "run_id": run.info.run_id,
        "experiment_id": run.info.experiment_id,
        "status": run.info.status,
        "start_time": run.info.start_time,
        "end_time": run.info.end_time,
        "artifact_uri": run.info.artifact_uri,
        "params": dict(run.data.params),
        "metrics": dict(run.data.metrics),
        "tags": dict(run.data.tags),
        "artifacts": artifacts,
    }


def delete_mlflow_experiment(mlflow_experiment_id: str) -> None:
    """Soft-delete an experiment in MLflow."""
    client = get_mlflow_client()
    try:
        client.delete_experiment(mlflow_experiment_id)
    except Exception:
        pass


def get_tracking_uri_for_training() -> str:
    """Return active tracking URI for training scripts."""
    uri = get_effective_tracking_uri()
    mlflow.set_tracking_uri(uri)
    return uri
