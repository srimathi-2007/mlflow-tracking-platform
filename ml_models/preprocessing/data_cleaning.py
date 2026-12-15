"""Data cleaning utilities for tabular ML datasets."""
import pandas as pd


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate rows and impute missing numeric/categorical values."""
    cleaned = df.copy()
    cleaned = cleaned.drop_duplicates()

    for col in cleaned.columns:
        if pd.api.types.is_numeric_dtype(cleaned[col]):
            if cleaned[col].isna().any():
                cleaned[col] = cleaned[col].fillna(cleaned[col].median())
        else:
            if cleaned[col].isna().any():
                mode_series = cleaned[col].mode()
                fill_val = mode_series.iloc[0] if not mode_series.empty else "unknown"
                cleaned[col] = cleaned[col].fillna(fill_val)

    return cleaned
