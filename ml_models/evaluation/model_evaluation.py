"""Extended model evaluation report helpers (confusion matrix, residuals, cluster counts)."""
from typing import Any, Dict
import numpy as np
from sklearn.metrics import classification_report, confusion_matrix


def build_classification_report_artifact(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    """Generate structured confusion matrix and classification report for artifact logging."""
    return {
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "classification_report": classification_report(y_true, y_pred, output_dict=True, zero_division=0),
    }


def build_regression_diagnostics_artifact(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, Any]:
    """Generate residual statistics for regression model evaluation."""
    residuals = y_true - y_pred
    return {
        "residual_mean": float(np.mean(residuals)),
        "residual_std": float(np.std(residuals)),
        "residual_min": float(np.min(residuals)),
        "residual_max": float(np.max(residuals)),
        "sample_predictions": [
            {"actual": float(a), "predicted": float(p)}
            for a, p in zip(y_true[:15], y_pred[:15])
        ],
    }


def build_clustering_diagnostics_artifact(labels: np.ndarray, centers: np.ndarray) -> Dict[str, Any]:
    """Generate cluster distribution and centroid summary."""
    unique, counts = np.unique(labels, return_counts=True)
    return {
        "cluster_sizes": {str(int(k)): int(v) for k, v in zip(unique, counts)},
        "cluster_centers": centers.tolist(),
    }
