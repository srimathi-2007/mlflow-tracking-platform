"""Experiment 4: CRM Lead Scoring Pipeline (ROC-AUC >= 0.78) with MLflow Tracking."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from ml_models.evaluation.metrics import compute_classification_metrics
from ml_models.preprocessing.data_cleaning import clean_dataframe
from ml_models.preprocessing.sklearn_compat import get_classification_estimators

LogisticRegression, RandomForestClassifier, _ = get_classification_estimators()

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CRM_CSV = ROOT_DIR / "ml_models" / "datasets" / "crm_leads.csv"
SAVED_MODELS_DIR = ROOT_DIR / "ml_models" / "saved_models"
OUTPUTS_DIR = ROOT_DIR / "outputs"


def prepare_lead_scoring_data(
    csv_path: Optional[str] = None,
    test_size: float = 0.2,
    random_state: int = 42,
) -> Dict[str, Any]:
    """Load CRM leads CSV, impute missing values, one-hot encode categoricals, split, and scale."""
    source_path = Path(csv_path) if csv_path and Path(csv_path).exists() else DEFAULT_CRM_CSV
    raw_df = pd.read_csv(source_path)
    df = clean_dataframe(raw_df)

    target_col = "converted" if "converted" in df.columns else df.columns[-1]
    id_col = "lead_id" if "lead_id" in df.columns else None
    lead_ids = df[id_col].tolist() if id_col else [f"LEAD-{i+1}" for i in range(len(df))]

    drop_cols = [target_col] + ([id_col] if id_col else [])
    X_raw = df.drop(columns=drop_cols)
    X_encoded = pd.get_dummies(X_raw, drop_first=False, dtype=float)
    feature_names = list(X_encoded.columns)
    X = X_encoded.to_numpy(dtype=float)
    y = df[target_col].to_numpy(dtype=int)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)
    X_all_s = scaler.transform(X)

    return {
        "df": df,
        "lead_ids": lead_ids,
        "X_all": X_all_s,
        "X_train": X_train_s,
        "X_test": X_test_s,
        "y_all": y,
        "y_train": y_train,
        "y_test": y_test,
        "feature_names": feature_names,
        "scaler": scaler,
        "dataset_name": source_path.name,
        "num_samples": int(len(df)),
    }


def _save_feature_importance_plot(
    feature_names: List[str],
    importances: np.ndarray,
    output_path: Path,
    title: str,
) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    order = np.argsort(importances)[-12:]
    top_names = [feature_names[i] for i in order]
    top_vals = [float(importances[i]) for i in order]

    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=150)
    bars = ax.barh(top_names, top_vals, color="#4f46e5", edgecolor="#312e81", alpha=0.92)
    ax.set_xlabel("Relative Feature Importance", fontsize=10, fontweight="bold")
    ax.set_title(title, fontsize=12, fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.35)
    for bar, val in zip(bars, top_vals):
        ax.text(
            val + max(top_vals) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.4f}",
            va="center",
            fontsize=8,
        )
    fig.tight_layout()
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)
    return output_path


def run_lead_scoring_experiment(
    tracking_uri: str = "http://127.0.0.1:5000",
    experiment_name: str = "CRM_Lead_Scoring_Experiment",
    algorithms: Optional[List[str]] = None,
    test_size: float = 0.2,
    random_state: int = 42,
    n_estimators: int = 120,
    max_depth: Optional[int] = 8,
    csv_path: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Train CRM lead-scoring classifiers, compute ROC-AUC, and export scored CSV + feature plot."""
    SAVED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    selected = algorithms or ["logistic_regression", "random_forest"]
    data = prepare_lead_scoring_data(
        csv_path=csv_path, test_size=test_size, random_state=random_state
    )
    X_train, X_test = data["X_train"], data["X_test"]
    y_train, y_test = data["y_train"], data["y_test"]

    builders = {
        "logistic_regression": (
            "Logistic Regression (Lead Scoring)",
            lambda: LogisticRegression(max_iter=500, random_state=random_state),
            {"max_iter": 500, "solver": "lbfgs"},
        ),
        "random_forest": (
            "Random Forest (Lead Scoring)",
            lambda: RandomForestClassifier(
                n_estimators=n_estimators, max_depth=max_depth, random_state=random_state
            ),
            {"n_estimators": n_estimators, "max_depth": str(max_depth)},
        ),
    }

    results: List[Dict[str, Any]] = []
    best_bundle = None
    best_auc = -1.0

    for algo_key in selected:
        if algo_key not in builders:
            continue
        algo_label, builder, algo_params = builders[algo_key]
        run_name = f"lead_{algo_key}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}"
        started_at = datetime.now(timezone.utc)
        start_perf = time.perf_counter()

        with mlflow.start_run(run_name=run_name) as run:
            model = builder()
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            y_prob = model.predict_proba(X_test)[:, 1]
            exec_time = round(time.perf_counter() - start_perf, 4)
            ended_at = datetime.now(timezone.utc)

            metrics = compute_classification_metrics(y_test, y_pred)
            auc_val = round(float(roc_auc_score(y_test, y_prob)), 6)
            metrics["roc_auc"] = auc_val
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
                "use_case": "crm_lead_scoring",
                "framework": "scikit-learn",
                "dataset": data["dataset_name"],
            }

            mlflow.log_params(params)
            mlflow.log_metrics(metrics)
            mlflow.set_tags(tags)

            # Extract feature importances (tree importance or abs logistic coefficients)
            if hasattr(model, "feature_importances_"):
                importances = np.asarray(model.feature_importances_, dtype=float)
            else:
                importances = np.abs(np.asarray(model.coef_[0], dtype=float))
                if importances.sum() > 0:
                    importances = importances / importances.sum()

            fi_plot_run = OUTPUTS_DIR / f"{run.info.run_id}_feature_importance.png"
            _save_feature_importance_plot(
                data["feature_names"],
                importances,
                fi_plot_run,
                f"Lead Scoring Feature Importance — {algo_label} (AUC={auc_val:.4f})",
            )

            all_probs = model.predict_proba(data["X_all"])[:, 1]
            all_preds = model.predict(data["X_all"])
            scored_df = data["df"].copy()
            scored_df["lead_score_probability"] = np.round(all_probs, 4)
            scored_df["lead_score_pct"] = np.round(all_probs * 100, 2)
            scored_df["lead_tier"] = pd.cut(
                all_probs,
                bins=[-0.01, 0.40, 0.70, 1.01],
                labels=["Cold", "Warm", "Hot"],
            )
            scored_df["predicted_converted"] = all_preds
            scored_df = scored_df.sort_values("lead_score_probability", ascending=False)

            scored_csv_run = OUTPUTS_DIR / f"{run.info.run_id}_scored_leads.csv"
            scored_df.to_csv(scored_csv_run, index=False)

            if auc_val > best_auc:
                best_auc = auc_val
                best_bundle = (fi_plot_run, scored_df, importances, algo_label, auc_val)

            model_file = SAVED_MODELS_DIR / f"{run.info.run_id}_lead_{algo_key}.joblib"
            joblib.dump(
                {"model": model, "scaler": data["scaler"], "features": data["feature_names"]},
                model_file,
            )

            diag_file = SAVED_MODELS_DIR / f"{run.info.run_id}_lead_scoring_summary.json"
            top_features = [
                {"feature": data["feature_names"][i], "importance": round(float(importances[i]), 6)}
                for i in np.argsort(importances)[::-1][:10]
            ]
            diag_file.write_text(
                json.dumps({"roc_auc": auc_val, "top_features": top_features}, indent=2),
                encoding="utf-8",
            )

            mlflow.log_artifact(str(model_file), artifact_path="saved_joblib")
            mlflow.log_artifact(str(diag_file), artifact_path="evaluation")
            mlflow.log_artifact(str(fi_plot_run), artifact_path="plots")
            mlflow.log_artifact(str(scored_csv_run), artifact_path="scored_outputs")
            model_info = mlflow.sklearn.log_model(
                sk_model=model,
                name="model",
                serialization_format="cloudpickle",
                pip_requirements=["scikit-learn", "joblib", "cloudpickle"],
            )

            log_text = (
                f"[{started_at.isoformat()}] Started CRM Lead Scoring run '{run_name}'\n"
                f"Dataset: {data['dataset_name']} ({data['num_samples']} leads, {len(data['feature_names'])} encoded features)\n"
                f"Algorithm: {algo_label} | ROC-AUC={auc_val:.4f} | Accuracy={metrics['accuracy']:.4f} | F1={metrics['f1_score']:.4f}\n"
                f"Exported: {scored_csv_run.name}, {fi_plot_run.name}\n"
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
                    "primary_metric_name": "roc_auc",
                    "primary_metric_value": auc_val,
                    "parameters": {k: str(v) for k, v in params.items()},
                    "metrics": metrics,
                    "tags": tags,
                    "model_uri": model_info.model_uri,
                    "artifact_uri": run.info.artifact_uri,
                    "saved_model_path": str(model_file),
                    "diagnostics_path": str(diag_file),
                    "scored_csv_path": str(scored_csv_run),
                    "feature_plot_path": str(fi_plot_run),
                    "logs": log_text,
                    "started_at": started_at,
                    "ended_at": ended_at,
                }
            )

    # Also save canonical outputs/scored_leads.csv & outputs/feature_importance.png for the best model
    if best_bundle is not None:
        _, best_scored_df, best_imp, best_label, best_auc_val = best_bundle
        best_scored_df.to_csv(OUTPUTS_DIR / "scored_leads.csv", index=False)
        _save_feature_importance_plot(
            data["feature_names"],
            best_imp,
            OUTPUTS_DIR / "feature_importance.png",
            f"CRM Lead Scoring Feature Importance — {best_label} (ROC-AUC={best_auc_val:.4f})",
        )

    return results


if __name__ == "__main__":
    out = run_lead_scoring_experiment(tracking_uri="sqlite:///mlflow/mlflow_backend.db")
    for item in out:
        print(f"{item['algorithm']}: ROC-AUC={item['metrics']['roc_auc']} Accuracy={item['metrics']['accuracy']}")
