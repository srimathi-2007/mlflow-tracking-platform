"""Experiment 3: K-Means Synthetic Clustering with MLflow Tracking."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import mlflow
import mlflow.sklearn

from ml_models.evaluation.metrics import compute_clustering_metrics
from ml_models.evaluation.model_evaluation import build_clustering_diagnostics_artifact
from ml_models.preprocessing.data_preprocessing import prepare_clustering_data
from ml_models.preprocessing.sklearn_compat import get_clustering_estimator

KMeans = get_clustering_estimator()

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
ROOT_DIR = Path(__file__).resolve().parents[2]
SAVED_MODELS_DIR = ROOT_DIR / "ml_models" / "saved_models"


def run_clustering_experiment(
    tracking_uri: str = "http://127.0.0.1:5000",
    experiment_name: str = "Customer_Segmentation_Clustering",
    n_clusters: int = 4,
    n_samples: int = 500,
    n_features: int = 4,
    random_state: int = 42,
    max_iter: int = 300,
    csv_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Train K-Means clustering and log parameters, metrics, and artifacts to MLflow."""
    SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    data = prepare_clustering_data(
        n_samples=n_samples,
        n_features=n_features,
        n_clusters=n_clusters,
        random_state=random_state,
        csv_path=csv_path,
    )
    X = data["X"]

    run_name = f"kmeans_k{n_clusters}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
    started_at = datetime.now(timezone.utc)
    start_perf = time.perf_counter()

    with mlflow.start_run(run_name=run_name) as run:
        model = KMeans(
            n_clusters=n_clusters,
            max_iter=max_iter,
            n_init=10,
            random_state=random_state,
        )
        labels = model.fit_predict(X)
        exec_time = round(time.perf_counter() - start_perf, 4)
        ended_at = datetime.now(timezone.utc)

        metrics = compute_clustering_metrics(X, labels, float(model.inertia_))
        metrics["execution_time"] = exec_time

        params = {
            "algorithm": "K-Means Clustering",
            "dataset": data["dataset_name"],
            "n_clusters": n_clusters,
            "max_iter": max_iter,
            "n_init": 10,
            "random_state": random_state,
            "num_samples": data["num_samples"],
            "num_features": len(data["feature_names"]),
        }
        tags = {
            "task_type": "clustering",
            "framework": "scikit-learn",
            "dataset": data["dataset_name"],
            "algorithm_key": "kmeans",
        }

        mlflow.log_params(params)
        mlflow.log_metrics(metrics)
        mlflow.set_tags(tags)

        model_file = SAVED_MODELS_DIR / f"{run.info.run_id}_kmeans.joblib"
        joblib.dump({"model": model, "scaler": data["scaler"], "features": data["feature_names"]}, model_file)

        diag_file = SAVED_MODELS_DIR / f"{run.info.run_id}_clustering_diagnostics.json"
        diag_payload = build_clustering_diagnostics_artifact(labels, model.cluster_centers_)
        diag_file.write_text(json.dumps(diag_payload, indent=2), encoding="utf-8")

        mlflow.log_artifact(str(model_file), artifact_path="saved_joblib")
        mlflow.log_artifact(str(diag_file), artifact_path="evaluation")
        model_info = mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            serialization_format="cloudpickle",
            pip_requirements=["scikit-learn", "joblib", "cloudpickle"],
        )

        log_text = (
            f"[{started_at.isoformat()}] Started clustering run '{run_name}'\n"
            f"Dataset: {data['dataset_name']} ({data['num_samples']} rows, {len(data['feature_names'])} features)\n"
            f"Algorithm: K-Means | n_clusters={n_clusters}, max_iter={max_iter}\n"
            f"Metrics: Silhouette={metrics['silhouette_score']:.4f}, Inertia={metrics['inertia']:.2f}, "
            f"Davies-Bouldin={metrics['davies_bouldin_score']:.4f}\n"
            f"[{ended_at.isoformat()}] Completed in {exec_time:.4f}s | MLflow Run ID: {run.info.run_id}"
        )

        return [
            {
                "run_id": run.info.run_id,
                "mlflow_experiment_id": run.info.experiment_id,
                "run_name": run_name,
                "algorithm": "K-Means Clustering",
                "dataset_name": data["dataset_name"],
                "status": "FINISHED",
                "execution_time": exec_time,
                "primary_metric_name": "silhouette_score",
                "primary_metric_value": metrics["silhouette_score"],
                "parameters": {k: str(v) for k, v in params.items()},
                "metrics": metrics,
                "tags": tags,
                "model_uri": model_info.model_uri,
                "artifact_uri": run.info.artifact_uri,
                "saved_model_path": str(model_file),
                "diagnostics_path": str(diag_file),
                "logs": log_text,
                "started_at": started_at,
                "ended_at": ended_at,
            }
        ]


if __name__ == "__main__":
    output = run_clustering_experiment(tracking_uri="sqlite:///mlflow/mlflow_backend.db")
    for item in output:
        print(f"{item['algorithm']}: silhouette={item['metrics']['silhouette_score']} run_id={item['run_id']}")
