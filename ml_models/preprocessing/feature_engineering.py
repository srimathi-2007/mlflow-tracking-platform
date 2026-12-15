"""Feature engineering and scaling utilities."""
from typing import Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler


def scale_features(
    X_train: np.ndarray, X_test: np.ndarray = None
) -> Tuple[np.ndarray, np.ndarray, StandardScaler]:
    """Fit a StandardScaler on training features and transform train (and optional test) sets."""
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test) if X_test is not None else None
    return X_train_scaled, X_test_scaled, scaler


def encode_categorical_columns(df: pd.DataFrame, exclude_cols=None) -> pd.DataFrame:
    """Encode non-numeric feature columns into numeric codes."""
    exclude_set = set(exclude_cols or [])
    result = df.copy()
    for col in result.columns:
        if col not in exclude_set and not pd.api.types.is_numeric_dtype(result[col]):
            result[col] = result[col].astype("category").cat.codes
    return result
