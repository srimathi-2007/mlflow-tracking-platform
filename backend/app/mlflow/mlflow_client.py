"""MLflow client management and tracking server connectivity checks."""
import os
from typing import Any, Dict, Optional
import httpx
import mlflow
from mlflow.tracking import MlflowClient

from backend.app.core.config import settings
from backend.app.core.logging import logger

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")


def check_mlflow_server(tracking_uri: Optional[str] = None, timeout: float = 1.0) -> Dict[str, Any]:
    """Check whether the configured MLflow Tracking Server is reachable."""
    uri = tracking_uri or settings.MLFLOW_TRACKING_URI
    if not uri.startswith("http"):
        return {"connected": True, "tracking_uri": uri, "mode": "local_store"}

    try:
        resp = httpx.get(f"{uri.rstrip('/')}/health", timeout=timeout)
        if resp.status_code < 400:
            return {"connected": True, "tracking_uri": uri, "mode": "tracking_server"}
    except Exception:
        pass

    try:
        resp = httpx.get(uri, timeout=timeout)
        if resp.status_code < 500:
            return {"connected": True, "tracking_uri": uri, "mode": "tracking_server"}
    except Exception as exc:
        logger.warning(f"MLflow HTTP server unreachable at {uri}: {exc}")

    return {"connected": False, "tracking_uri": uri, "mode": "fallback_store"}


def get_effective_tracking_uri(override_uri: Optional[str] = None) -> str:
    """Return HTTP tracking URI when reachable, else local SQLite MLflow backend store."""
    from pathlib import Path

    target = override_uri or settings.MLFLOW_TRACKING_URI
    status = check_mlflow_server(target)
    if status["connected"]:
        return target
    Path(settings.MLFLOW_ARTIFACT_ROOT).mkdir(parents=True, exist_ok=True)
    fb = settings.MLFLOW_BACKEND_STORE_URI
    if fb.startswith("sqlite:///"):
        Path(fb.replace("sqlite:///", "")).parent.mkdir(parents=True, exist_ok=True)
    logger.info(f"Using fallback MLflow store: {fb}")
    return fb


def get_mlflow_client(override_uri: Optional[str] = None) -> MlflowClient:
    """Instantiate an MlflowClient bound to the effective tracking URI."""
    uri = get_effective_tracking_uri(override_uri)
    mlflow.set_tracking_uri(uri)
    return MlflowClient(tracking_uri=uri)
