"""Experiment 1: Iris Multi-Algorithm Classification with MLflow Tracking."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import mlflow
import mlflow.sklearn

from ml_models.evaluation.metrics import compute_classification_metrics
from ml_models.evaluation.model_evaluation import build_classification_report_artifact
from ml_models.preprocessing.data_preprocessing import prepare_classification_data
from ml_models.preprocessing.sklearn_compat import get_classification_estimators

LogisticRegression, RandomForestClassifier, DecisionTreeClassifier = get_classification_estimators()

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
ROOT_DIR = Path(__file__).resolve().parents[2]
SAVED_MODELS_DIR = ROOT_DIR / "ml_models" / "saved_models"


def run_classification_experiment(
    tracking_uri: str = "http://127.0.0.1:5000",
    experiment_name: str = "Iris_Classification_Experiment",
    algorithms: Optional[List[str]] = None,
    test_size: float = 0.2,
    random_state: int = 42,
    max_iter: int = 200,
    n_estimators: int = 100,
    max_depth: Optional[int] = 5,
    csv_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Train Logistic Regression, Random Forest, and Decision Tree and log runs to MLflow."""
    SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    selected_algorithms = algorithms or [
        "logistic_regression",
        "random_forest",
        "decision_tree",
    ]
    data = prepare_classification_data(
        test_size=test_size, random_state=random_state, csv_path=csv_path
    )
    X_train, X_test = data["X_train"], data["X_test"]
    y_train, y_test = data["y_train"], data["y_test"]

    model_builders = {
        "logistic_regression": (
            "Logistic Regression",
            lambda: LogisticRegression(max_iter=max_iter, random_state=random_state),
            {"max_iter": max_iter, "solver": "lbfgs"},
        ),
        "random_forest": (
            "Random Forest Classifier",
            lambda: RandomForestClassifier(
                n_estimators=n_estimators, max_depth=max_depth, random_state=random_state
            ),
            {"n_estimators": n_estimators, "max_depth": str(max_depth)},
        ),
        "decision_tree": (
            "Decision Tree Classifier",
            lambda: DecisionTreeClassifier(max_depth=max_depth, random_state=random_state),
            {"max_depth": str(max_depth), "criterion": "gini"},
        ),
    }

    results: List[Dict[str, Any]] = []
    for algo_key in selected_algorithms:
        if algo_key not in model_builders:
            continue

        algo_label, builder, algo_params = model_builders[algo_key]
        run_name = f"{algo_key}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        started_at = datetime.now(timezone.utc)
        start_perf = time.perf_counter()

        with mlflow.start_run(run_name=run_name) as run:
            model = builder()
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            exec_time = round(time.perf_counter() - start_perf, 4)
            ended_at = datetime.now(timezone.utc)

            metrics = compute_classification_metrics(y_test, y_pred)
            metrics["execution_time"] = exec_time

            params = {
                "algorithm": algo_label,
                "dataset": data["dataset_name"],
                "test_size": test_size,
                "random_state": random_state,
                "num_samples": data["num_samples"],
                "num_features": len(data["feature_names"]),
                **algo_params,
            }
            tags = {
                "task_type": "classification",
                "framework": "scikit-learn",
                "dataset": data["dataset_name"],
                "algorithm_key": algo_key,
            }

            mlflow.log_params(params)
            mlflow.log_metrics(metrics)
            mlflow.set_tags(tags)

            # Save local joblib bundle and evaluation JSON report, then log to MLflow
            model_file = SAVED_MODELS_DIR / f"{run.info.run_id}_{algo_key}.joblib"
            joblib.dump({"model": model, "scaler": data["scaler"], "features": data["feature_names"]}, model_file)

            diag_file = SAVED_MODELS_DIR / f"{run.info.run_id}_classification_report.json"
            diag_payload = build_classification_report_artifact(y_test, y_pred)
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
                f"[{started_at.isoformat()}] Started classification run '{run_name}'\n"
                f"Dataset: {data['dataset_name']} ({data['num_samples']} rows, {len(data['feature_names'])} features)\n"
                f"Algorithm: {algo_label} | Params: {algo_params}\n"
                f"Metrics: Accuracy={metrics['accuracy']:.4f}, Precision={metrics['precision']:.4f}, "
                f"Recall={metrics['recall']:.4f}, F1={metrics['f1_score']:.4f}\n"
                f"[{ended_at.isoformat()}] Completed in {exec_time:.4f}s | MLflow Run ID: {run.info.run_id}"
            )

            results.append(
                {
                    "run_id": run.info.run_id,
                    "mlflow_experiment_id": run.info.experiment_id,
                    "run_name": run_name,
                    "algorithm": algo_label,
                    "dataset_name": data["dataset_name"],
                    "status": "FINISHED",
                    "execution_time": exec_time,
                    "primary_metric_name": "accuracy",
                    "primary_metric_value": metrics["accuracy"],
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
            )

    return results


if __name__ == "__main__":
    output = run_classification_experiment(tracking_uri="sqlite:///mlflow/mlflow_backend.db")
    for item in output:
        print(f"{item['algorithm']}: accuracy={item['metrics']['accuracy']} run_id={item['run_id']}")
