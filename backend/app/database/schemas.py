"""Pydantic request and response schemas for API validation."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ---------------------------------------------------------------------------
# Auth & User Schemas
# ---------------------------------------------------------------------------
class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=255)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="ML Engineer", max_length=50)


class UserLogin(BaseModel):
    email: str
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[str] = None
    theme_preference: Optional[str] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    full_name: str
    role: str
    is_active: bool
    theme_preference: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ---------------------------------------------------------------------------
# Experiment Schemas
# ---------------------------------------------------------------------------
class ExperimentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = ""
    task_type: str = Field(default="classification", pattern="^(classification|regression|clustering|custom)$")
    tags: Optional[Dict[str, str]] = Field(default_factory=dict)


class ExperimentResponse(BaseModel):
    id: int
    mlflow_experiment_id: Optional[str] = None
    name: str
    description: Optional[str] = ""
    task_type: str
    status: str
    tags: Dict[str, Any] = Field(default_factory=dict)
    run_count: int = 0
    best_metric_name: Optional[str] = None
    best_metric_value: Optional[float] = None
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Run, Parameters & Metrics Schemas
# ---------------------------------------------------------------------------
class RunResponse(BaseModel):
    id: int
    run_id: str
    experiment_id: int
    experiment_name: Optional[str] = None
    run_name: str
    algorithm: str
    dataset_name: str
    status: str
    execution_time: float
    primary_metric_name: Optional[str] = None
    primary_metric_value: Optional[float] = None
    parameters: Dict[str, str] = Field(default_factory=dict)
    metrics: Dict[str, float] = Field(default_factory=dict)
    tags: Dict[str, Any] = Field(default_factory=dict)
    logs: Optional[str] = ""
    model_uri: Optional[str] = None
    artifact_uri: Optional[str] = None
    started_at: datetime
    ended_at: Optional[datetime] = None


class RunCompareRequest(BaseModel):
    run_ids: List[str] = Field(..., min_length=2)


# ---------------------------------------------------------------------------
# ML Training Request Schemas
# ---------------------------------------------------------------------------
class ClassificationTrainRequest(BaseModel):
    experiment_id: Optional[int] = None
    experiment_name: str = "Iris_Classification_Experiment"
    algorithms: List[str] = Field(
        default=["logistic_regression", "random_forest", "decision_tree"]
    )
    test_size: float = Field(default=0.2, ge=0.1, le=0.5)
    random_state: int = 42
    max_iter: int = Field(default=200, ge=50, le=2000)
    n_estimators: int = Field(default=100, ge=10, le=500)
    max_depth: Optional[int] = Field(default=5, ge=1, le=50)
    dataset_id: Optional[int] = None


class RegressionTrainRequest(BaseModel):
    experiment_id: Optional[int] = None
    experiment_name: str = "Housing_Regression_Experiment"
    algorithms: List[str] = Field(
        default=["linear_regression", "random_forest_regressor"]
    )
    test_size: float = Field(default=0.2, ge=0.1, le=0.5)
    random_state: int = 42
    n_estimators: int = Field(default=100, ge=10, le=500)
    max_depth: Optional[int] = Field(default=10, ge=1, le=50)
    dataset_id: Optional[int] = None


class ClusteringTrainRequest(BaseModel):
    experiment_id: Optional[int] = None
    experiment_name: str = "Customer_Segmentation_Clustering"
    n_clusters: int = Field(default=4, ge=2, le=15)
    n_samples: int = Field(default=500, ge=50, le=5000)
    n_features: int = Field(default=4, ge=2, le=20)
    random_state: int = 42
    max_iter: int = Field(default=300, ge=50, le=1000)
    dataset_id: Optional[int] = None


class LeadScoringTrainRequest(BaseModel):
    experiment_id: Optional[int] = None
    experiment_name: str = "CRM_Lead_Scoring_Experiment"
    algorithms: List[str] = Field(default=["logistic_regression", "random_forest"])
    test_size: float = Field(default=0.2, ge=0.1, le=0.5)
    random_state: int = 42
    n_estimators: int = Field(default=120, ge=10, le=500)
    max_depth: Optional[int] = Field(default=8, ge=1, le=50)
    dataset_id: Optional[int] = None


# ---------------------------------------------------------------------------
# Model Registry Schemas
# ---------------------------------------------------------------------------
class RegisterModelRequest(BaseModel):
    run_id: str
    model_name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = ""
    stage: str = Field(default="Staging", pattern="^(None|Staging|Production|Archived)$")


class StageTransitionRequest(BaseModel):
    version: int
    stage: str = Field(..., pattern="^(None|Staging|Production|Archived)$")


class ModelVersionResponse(BaseModel):
    id: int
    version: int
    mlflow_run_id: Optional[str] = None
    stage: str
    status: str
    algorithm: Optional[str] = None
    accuracy_or_score: Optional[float] = None
    metric_name: Optional[str] = None
    source_uri: Optional[str] = None
    description: Optional[str] = ""
    created_at: datetime


class RegisteredModelResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = ""
    task_type: str
    latest_version: int
    best_metric_name: Optional[str] = None
    best_metric_value: Optional[float] = None
    versions: List[ModelVersionResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


# ---------------------------------------------------------------------------
# Dataset & Artifact Schemas
# ---------------------------------------------------------------------------
class DatasetResponse(BaseModel):
    id: int
    name: str
    filename: str
    file_size_bytes: int
    num_rows: int
    num_columns: int
    missing_values_count: int
    columns: List[Dict[str, Any]] = Field(default_factory=list)
    missing_summary: Dict[str, int] = Field(default_factory=dict)
    preview: List[Dict[str, Any]] = Field(default_factory=list)
    description: Optional[str] = ""
    uploaded_by: str
    created_at: datetime


class ArtifactResponse(BaseModel):
    id: int
    run_db_id: int
    mlflow_run_id: str
    name: str
    artifact_type: str
    file_path: str
    storage_uri: str
    file_size_bytes: int
    created_at: datetime
