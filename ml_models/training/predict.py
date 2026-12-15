"""Inference helper for loading saved joblib or MLflow models and running predictions."""
from pathlib import Path
from typing import Any, List
import joblib
import mlflow.pyfunc
import numpy as np


def predict_from_joblib(model_path: str, features: List[List[float]]) -> List[Any]:
    """Load a saved joblib bundle (model + optional scaler) and predict."""
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(f"Saved model not found at {model_path}")
    bundle = joblib.load(path)
    model = bundle["model"] if isinstance(bundle, dict) and "model" in bundle else bundle
    scaler = bundle.get("scaler") if isinstance(bundle, dict) else None
    arr = np.array(features, dtype=float)
    if scaler is not None:
        arr = scaler.transform(arr)
    return model.predict(arr).tolist()


def predict_from_mlflow_uri(model_uri: str, features: List[List[float]], tracking_uri: str = "http://127.0.0.1:5000") -> List[Any]:
    """Load a model directly from an MLflow URI and run predictions."""
    mlflow.set_tracking_uri(tracking_uri)
    loaded = mlflow.pyfunc.load_model(model_uri)
    preds = loaded.predict(np.array(features, dtype=float))
    return np.asarray(preds).tolist()
