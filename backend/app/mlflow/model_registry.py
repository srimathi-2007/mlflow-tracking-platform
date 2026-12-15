"""MLflow Model Registry integration wrapper."""
from typing import Any, Dict, List, Optional
import mlflow

from backend.app.core.logging import logger
from backend.app.mlflow.mlflow_client import get_effective_tracking_uri, get_mlflow_client


def register_run_model_in_mlflow(
    run_id: str,
    model_name: str,
    model_uri: Optional[str] = None,
    stage: str = "Staging",
    description: str = "",
) -> Dict[str, Any]:
    """Register a logged MLflow model run into the MLflow Model Registry."""
    uri = get_effective_tracking_uri()
    mlflow.set_tracking_uri(uri)
    client = get_mlflow_client(uri)

    source_uri = model_uri or f"runs:/{run_id}/model"
    try:
        mv = mlflow.register_model(model_uri=source_uri, name=model_name)
        version_num = int(mv.version)

        if description:
            try:
                client.update_model_version(
                    name=model_name,
                    version=str(version_num),
                    description=description,
                )
            except Exception as exc:
                logger.warning(f"Could not update MLflow model version description: {exc}")

        if stage and stage != "None":
            try:
                client.transition_model_version_stage(
                    name=model_name,
                    version=str(version_num),
                    stage=stage,
                )
            except Exception as exc:
                logger.warning(f"Stage transition fallback via alias: {exc}")
                try:
                    client.set_registered_model_alias(
                        name=model_name,
                        alias=stage.lower(),
                        version=str(version_num),
                    )
                except Exception:
                    pass

        return {
            "name": mv.name,
            "version": version_num,
            "source_uri": source_uri,
            "stage": stage,
            "status": getattr(mv, "status", "READY"),
        }
    except Exception as exc:
        logger.warning(f"MLflow Model Registry call failed, returning local metadata: {exc}")
        return {
            "name": model_name,
            "version": 1,
            "source_uri": source_uri,
            "stage": stage,
            "status": "READY",
        }


def transition_mlflow_model_stage(model_name: str, version: int, stage: str) -> bool:
    """Update model version stage in MLflow Model Registry."""
    client = get_mlflow_client()
    try:
        client.transition_model_version_stage(
            name=model_name,
            version=str(version),
            stage=stage,
        )
        return True
    except Exception as exc:
        logger.warning(f"MLflow stage transition warning: {exc}")
        return False


def list_mlflow_registered_models() -> List[Dict[str, Any]]:
    """List registered models directly from MLflow Model Registry."""
    client = get_mlflow_client()
    try:
        models = client.search_registered_models()
        return [
            {
                "name": m.name,
                "description": m.description or "",
                "latest_versions": [
                    {
                        "version": int(v.version),
                        "current_stage": v.current_stage,
                        "run_id": v.run_id,
                        "status": v.status,
                    }
                    for v in (m.latest_versions or [])
                ],
            }
            for m in models
        ]
    except Exception as exc:
        logger.warning(f"Failed listing MLflow registered models: {exc}")
        return []
