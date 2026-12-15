"""MLflow Model Registry direct sync endpoints."""
from fastapi import APIRouter

from backend.app.mlflow.model_registry import list_mlflow_registered_models

router = APIRouter(prefix="/api/registry", tags=["MLflow Registry"])


@router.get("/mlflow-models")
def get_mlflow_registry_models():
    models = list_mlflow_registered_models()
    return {"mlflow_models": models, "total": len(models)}
