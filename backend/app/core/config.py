"""Backend core configuration using Pydantic Settings."""
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "MLflow Experiment Tracking Platform"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "mlflow-platform-super-secret-jwt-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    DATABASE_URL: str = f"sqlite:///{(BASE_DIR / 'database' / 'mlflow_platform.db').as_posix()}"

    MLFLOW_TRACKING_URI: str = "http://127.0.0.1:5000"
    MLFLOW_BACKEND_STORE_URI: str = f"sqlite:///{(BASE_DIR / 'mlflow' / 'mlflow_backend.db').as_posix()}"
    MLFLOW_ARTIFACT_ROOT: str = str(BASE_DIR / "mlflow" / "artifacts")
    MLFLOW_HOST: str = "127.0.0.1"
    MLFLOW_PORT: int = 5000

    BACKEND_HOST: str = "127.0.0.1"
    BACKEND_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"

    DATASETS_DIR: str = str(BASE_DIR / "ml_models" / "datasets")
    SAVED_MODELS_DIR: str = str(BASE_DIR / "ml_models" / "saved_models")
    ARTIFACTS_DIR: str = str(BASE_DIR / "mlflow" / "artifacts")

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


settings = Settings()
