"""Evaluation metric computation for classification, regression, and clustering."""
from typing import Dict
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    calinski_harabasz_score,
    davies_bouldin_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    silhouette_score,
)


def compute_classification_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Compute Accuracy, Precision, Recall, and F1-Score (weighted)."""
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 6),
        "precision": round(float(precision_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "recall": round(float(recall_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
        "f1_score": round(float(f1_score(y_true, y_pred, average="weighted", zero_division=0)), 6),
    }


def compute_regression_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Compute MAE, MSE, RMSE, and R2 Score."""
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_true, y_pred))
    return {
        "mae": round(mae, 6),
        "mse": round(mse, 6),
        "rmse": round(rmse, 6),
        "r2_score": round(r2, 6),
    }


def compute_clustering_metrics(X: np.ndarray, labels: np.ndarray, inertia: float) -> Dict[str, float]:
    """Compute Silhouette Score, Inertia, Davies-Bouldin, and Calinski-Harabasz scores."""
    unique_labels = len(set(labels))
    sil = float(silhouette_score(X, labels)) if unique_labels > 1 and len(X) > unique_labels else 0.0
    db = float(davies_bouldin_score(X, labels)) if unique_labels > 1 else 0.0
    ch = float(calinski_harabasz_score(X, labels)) if unique_labels > 1 else 0.0
    return {
        "silhouette_score": round(sil, 6),
        "inertia": round(float(inertia), 6),
        "davies_bouldin_score": round(db, 6),
        "calinski_harabasz_score": round(ch, 6),
    }
