"""SQLAlchemy ORM models for all 10 required platform tables."""
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from backend.app.database.connection import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    role = Column(String(50), default="ML Engineer", nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    theme_preference = Column(String(20), default="dark", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    experiments = relationship("Experiment", back_populates="owner")
    activity_logs = relationship("ActivityLog", back_populates="user")


class Experiment(Base):
    __tablename__ = "experiments"

    id = Column(Integer, primary_key=True, index=True)
    mlflow_experiment_id = Column(String(128), unique=True, nullable=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, default="", nullable=True)
    task_type = Column(String(50), default="classification", nullable=False)
    status = Column(String(50), default="active", nullable=False)
    tags = Column(Text, default="{}", nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    owner = relationship("User", back_populates="experiments")
    runs = relationship("ExperimentRun", back_populates="experiment", cascade="all, delete-orphan")


class ExperimentRun(Base):
    __tablename__ = "experiment_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(128), unique=True, nullable=False, index=True)
    experiment_id = Column(Integer, ForeignKey("experiments.id", ondelete="CASCADE"), nullable=False, index=True)
    run_name = Column(String(255), nullable=False)
    algorithm = Column(String(120), nullable=False)
    dataset_name = Column(String(120), nullable=False)
    status = Column(String(50), default="FINISHED", nullable=False)
    execution_time = Column(Float, default=0.0, nullable=False)
    primary_metric_name = Column(String(80), nullable=True)
    primary_metric_value = Column(Float, nullable=True)
    tags = Column(Text, default="{}", nullable=True)
    logs = Column(Text, default="", nullable=True)
    model_uri = Column(String(500), nullable=True)
    artifact_uri = Column(String(500), nullable=True)
    started_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    experiment = relationship("Experiment", back_populates="runs")
    parameters = relationship("Parameter", back_populates="run", cascade="all, delete-orphan")
    metrics = relationship("Metric", back_populates="run", cascade="all, delete-orphan")
    artifacts = relationship("Artifact", back_populates="run", cascade="all, delete-orphan")
    model_versions = relationship("ModelVersion", back_populates="run")


class Parameter(Base):
    __tablename__ = "parameters"

    id = Column(Integer, primary_key=True, index=True)
    run_db_id = Column(Integer, ForeignKey("experiment_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(150), nullable=False)
    value = Column(String(500), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    run = relationship("ExperimentRun", back_populates="parameters")


class Metric(Base):
    __tablename__ = "metrics"

    id = Column(Integer, primary_key=True, index=True)
    run_db_id = Column(Integer, ForeignKey("experiment_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(150), nullable=False, index=True)
    value = Column(Float, nullable=False)
    step = Column(Integer, default=0, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    run = relationship("ExperimentRun", back_populates="metrics")


class RegisteredModel(Base):
    __tablename__ = "registered_models"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, nullable=False, index=True)
    description = Column(Text, default="", nullable=True)
    task_type = Column(String(50), default="classification", nullable=False)
    latest_version = Column(Integer, default=1, nullable=False)
    best_metric_name = Column(String(80), nullable=True)
    best_metric_value = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    versions = relationship("ModelVersion", back_populates="registered_model", cascade="all, delete-orphan")


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    registered_model_id = Column(
        Integer, ForeignKey("registered_models.id", ondelete="CASCADE"), nullable=False, index=True
    )
    version = Column(Integer, nullable=False)
    run_db_id = Column(Integer, ForeignKey("experiment_runs.id", ondelete="SET NULL"), nullable=True)
    mlflow_run_id = Column(String(128), nullable=True)
    stage = Column(String(50), default="Staging", nullable=False)
    status = Column(String(50), default="READY", nullable=False)
    algorithm = Column(String(120), nullable=True)
    accuracy_or_score = Column(Float, nullable=True)
    metric_name = Column(String(80), nullable=True)
    source_uri = Column(String(500), nullable=True)
    description = Column(Text, default="", nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    registered_model = relationship("RegisteredModel", back_populates="versions")
    run = relationship("ExperimentRun", back_populates="model_versions")


class Dataset(Base):
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, default=0, nullable=False)
    num_rows = Column(Integer, default=0, nullable=False)
    num_columns = Column(Integer, default=0, nullable=False)
    missing_values_count = Column(Integer, default=0, nullable=False)
    columns_json = Column(Text, default="[]", nullable=False)
    missing_summary_json = Column(Text, default="{}", nullable=False)
    preview_json = Column(Text, default="[]", nullable=False)
    description = Column(Text, default="", nullable=True)
    uploaded_by = Column(String(120), default="admin", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class Artifact(Base):
    __tablename__ = "artifacts"

    id = Column(Integer, primary_key=True, index=True)
    run_db_id = Column(Integer, ForeignKey("experiment_runs.id", ondelete="CASCADE"), nullable=False, index=True)
    mlflow_run_id = Column(String(128), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    artifact_type = Column(String(80), default="model", nullable=False)
    file_path = Column(String(500), nullable=False)
    storage_uri = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    run = relationship("ExperimentRun", back_populates="artifacts")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(120), nullable=False)
    entity_type = Column(String(80), nullable=False)
    entity_id = Column(String(128), nullable=True)
    details = Column(Text, default="", nullable=True)
    status = Column(String(40), default="success", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="activity_logs")
