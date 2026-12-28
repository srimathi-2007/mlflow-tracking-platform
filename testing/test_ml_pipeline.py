"""End-to-end verification tests for all 3 MLflow experiments (Classification, Regression, Clustering)."""
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml_models.experiments.experiment_01_classification import run_classification_experiment
from ml_models.experiments.experiment_02_regression import run_regression_experiment
from ml_models.experiments.experiment_03_clustering import run_clustering_experiment
from ml_models.experiments.experiment_04_lead_scoring import run_lead_scoring_experiment

LOCAL_MLFLOW_URI = f"sqlite:///{(ROOT_DIR / 'mlflow' / 'mlflow_backend.db').as_posix()}"


def test_classification_pipeline_mlflow():
    results = run_classification_experiment(
        tracking_uri=LOCAL_MLFLOW_URI,
        experiment_name="Testing_Classification_Suite",
    )
    assert len(results) == 3
    for r in results:
        assert r["status"] == "FINISHED"
        assert r["metrics"]["accuracy"] >= 0.80
        assert Path(r["saved_model_path"]).exists()


def test_regression_pipeline_mlflow():
    results = run_regression_experiment(
        tracking_uri=LOCAL_MLFLOW_URI,
        experiment_name="Testing_Regression_Suite",
    )
    assert len(results) == 2
    for r in results:
        assert r["status"] == "FINISHED"
        assert "r2_score" in r["metrics"]
        assert "rmse" in r["metrics"]
        assert Path(r["saved_model_path"]).exists()


def test_clustering_pipeline_mlflow():
    results = run_clustering_experiment(
        tracking_uri=LOCAL_MLFLOW_URI,
        experiment_name="Testing_Clustering_Suite",
        n_clusters=4,
    )
    assert len(results) == 1
    assert results[0]["status"] == "FINISHED"
    assert results[0]["metrics"]["silhouette_score"] > 0.3
    assert Path(results[0]["saved_model_path"]).exists()


def test_lead_scoring_pipeline_mlflow():
    results = run_lead_scoring_experiment(
        tracking_uri=LOCAL_MLFLOW_URI,
        experiment_name="Testing_Lead_Scoring_Suite",
    )
    assert len(results) == 2
    best_auc = max(r["metrics"]["roc_auc"] for r in results)
    assert best_auc >= 0.78
    assert (ROOT_DIR / "outputs" / "scored_leads.csv").exists()
    assert (ROOT_DIR / "outputs" / "feature_importance.png").exists()
