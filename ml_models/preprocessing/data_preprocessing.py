"""Dataset loading and preprocessing pipelines for classification, regression, and clustering."""
from pathlib import Path
from typing import Dict, Optional, Tuple
import numpy as np
import pandas as pd
from sklearn.datasets import fetch_california_housing, load_iris, make_blobs, make_regression
from sklearn.model_selection import train_test_split

from ml_models.preprocessing.data_cleaning import clean_dataframe
from ml_models.preprocessing.feature_engineering import encode_categorical_columns, scale_features


def prepare_classification_data(
    test_size: float = 0.2,
    random_state: int = 42,
    csv_path: Optional[str] = None,
) -> Dict:
    """Load Iris or custom CSV dataset, clean, split, and scale features."""
    if csv_path and Path(csv_path).exists():
        df = clean_dataframe(pd.read_csv(csv_path))
        if "target" in df.columns:
            target_col = "target"
            drop_cols = [c for c in ["target", "species"] if c in df.columns]
        else:
            target_col = df.columns[-1]
            drop_cols = [target_col]
        y_raw = df[target_col]
        if not pd.api.types.is_numeric_dtype(y_raw):
            y = y_raw.astype("category").cat.codes.to_numpy()
        else:
            y = y_raw.to_numpy()
        X_df = encode_categorical_columns(df.drop(columns=drop_cols))
        feature_names = list(X_df.columns)
        X = X_df.to_numpy(dtype=float)
        dataset_name = Path(csv_path).stem
    else:
        iris = load_iris(as_frame=True)
        X = iris.data.to_numpy(dtype=float)
        y = iris.target.to_numpy()
        feature_names = list(iris.feature_names)
        dataset_name = "Iris Dataset"

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    X_train_s, X_test_s, scaler = scale_features(X_train, X_test)
    return {
        "X_train": X_train_s,
        "X_test": X_test_s,
        "y_train": y_train,
        "y_test": y_test,
        "feature_names": feature_names,
        "dataset_name": dataset_name,
        "scaler": scaler,
        "num_samples": int(len(X)),
    }


def prepare_regression_data(
    test_size: float = 0.2,
    random_state: int = 42,
    csv_path: Optional[str] = None,
) -> Dict:
    """Load California Housing (or custom CSV) dataset, clean, split, and scale."""
    if csv_path and Path(csv_path).exists():
        df = clean_dataframe(pd.read_csv(csv_path))
        target_col = "MedHouseVal" if "MedHouseVal" in df.columns else df.columns[-1]
        y = df[target_col].to_numpy(dtype=float)
        X_df = encode_categorical_columns(df.drop(columns=[target_col]))
        feature_names = list(X_df.columns)
        X = X_df.to_numpy(dtype=float)
        dataset_name = Path(csv_path).stem
    else:
        bundled_housing = Path(__file__).resolve().parents[1] / "datasets" / "housing_regression.csv"
        if bundled_housing.exists():
            df = clean_dataframe(pd.read_csv(bundled_housing))
            X = df.drop(columns=["MedHouseVal"]).to_numpy(dtype=float)
            y = df["MedHouseVal"].to_numpy(dtype=float)
            feature_names = [c for c in df.columns if c != "MedHouseVal"]
            dataset_name = "California Housing Dataset"
        else:
            try:
                housing = fetch_california_housing(as_frame=True)
                df = housing.frame.head(2000).copy()
                X = df.drop(columns=["MedHouseVal"]).to_numpy(dtype=float)
                y = df["MedHouseVal"].to_numpy(dtype=float)
                feature_names = list(housing.feature_names)
                dataset_name = "California Housing Dataset"
            except Exception:
                X, y = make_regression(n_samples=1000, n_features=8, noise=10.0, random_state=random_state)
                feature_names = [f"feature_{i+1}" for i in range(8)]
                dataset_name = "Synthetic Housing Regression"

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )
    X_train_s, X_test_s, scaler = scale_features(X_train, X_test)
    return {
        "X_train": X_train_s,
        "X_test": X_test_s,
        "y_train": y_train,
        "y_test": y_test,
        "feature_names": feature_names,
        "dataset_name": dataset_name,
        "scaler": scaler,
        "num_samples": int(len(X)),
    }


def prepare_clustering_data(
    n_samples: int = 500,
    n_features: int = 4,
    n_clusters: int = 4,
    random_state: int = 42,
    csv_path: Optional[str] = None,
) -> Dict:
    """Generate synthetic clustering dataset or load custom CSV and scale features."""
    if csv_path and Path(csv_path).exists():
        df = clean_dataframe(pd.read_csv(csv_path))
        drop_cols = [c for c in ["true_cluster", "target", "cluster"] if c in df.columns]
        X_df = encode_categorical_columns(df.drop(columns=drop_cols) if drop_cols else df)
        X = X_df.to_numpy(dtype=float)
        feature_names = list(X_df.columns)
        dataset_name = Path(csv_path).stem
    else:
        X, _ = make_blobs(
            n_samples=n_samples,
            centers=n_clusters,
            n_features=n_features,
            cluster_std=1.25,
            random_state=random_state,
        )
        feature_names = [f"feature_{i+1}" for i in range(n_features)]
        dataset_name = "Synthetic Clustering Blobs"

    X_scaled, _, scaler = scale_features(X)
    return {
        "X": X_scaled,
        "feature_names": feature_names,
        "dataset_name": dataset_name,
        "scaler": scaler,
        "num_samples": int(len(X)),
    }
