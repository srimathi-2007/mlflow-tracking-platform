"""Unified CLI training entry point to execute all 3 MLflow experiments."""
import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from ml_models.experiments.experiment_01_classification import run_classification_experiment
from ml_models.experiments.experiment_02_regression import run_regression_experiment
from ml_models.experiments.experiment_03_clustering import run_clustering_experiment


def main() -> None:
    parser = argparse.ArgumentParser(description="Run MLflow Tracking Platform experiments.")
    parser.add_argument(
        "--task",
        choices=["all", "classification", "regression", "clustering"],
        default="all",
    )
    parser.add_argument("--tracking-uri", default="http://127.0.0.1:5000")
    args = parser.parse_args()

    if args.task in ("all", "classification"):
        res = run_classification_experiment(tracking_uri=args.tracking_uri)
        print(f"Classification runs completed: {len(res)}")
    if args.task in ("all", "regression"):
        res = run_regression_experiment(tracking_uri=args.tracking_uri)
        print(f"Regression runs completed: {len(res)}")
    if args.task in ("all", "clustering"):
        res = run_clustering_experiment(tracking_uri=args.tracking_uri)
        print(f"Clustering runs completed: {len(res)}")


if __name__ == "__main__":
    main()
