"""Experiment runs and ML training execution endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from backend.app.core.security import get_optional_user
from backend.app.database.connection import get_db
from backend.app.database.models import User
from backend.app.database.schemas import (
    ClassificationTrainRequest,
    ClusteringTrainRequest,
    LeadScoringTrainRequest,
    RegressionTrainRequest,
    RunCompareRequest,
)
from backend.app.services.tracking_service import (
    compare_runs,
    execute_classification_training,
    execute_clustering_training,
    execute_lead_scoring_training,
    execute_regression_training,
    get_run_by_run_id,
    list_runs,
)

router = APIRouter(tags=["Runs & ML Training"])


@router.get("/api/runs")
def get_runs(
    experiment_id: Optional[int] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    runs = list_runs(
        db,
        experiment_id=experiment_id,
        status_filter=status_filter,
        search=search,
        limit=limit,
    )
    return {"runs": runs, "total": len(runs)}


@router.post("/api/runs/compare")
def compare_experiment_runs(payload: RunCompareRequest, db: Session = Depends(get_db)):
    return compare_runs(db, payload.run_ids)


@router.get("/api/runs/{run_id}")
def get_run_detail(run_id: str, db: Session = Depends(get_db)):
    return get_run_by_run_id(db, run_id)


@router.post("/api/ml/train/classification")
def train_classification(
    payload: ClassificationTrainRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return execute_classification_training(db, payload, user_id=user_id)


@router.post("/api/ml/train/regression")
def train_regression(
    payload: RegressionTrainRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return execute_regression_training(db, payload, user_id=user_id)


@router.post("/api/ml/train/clustering")
def train_clustering(
    payload: ClusteringTrainRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return execute_clustering_training(db, payload, user_id=user_id)


@router.post("/api/ml/train/lead-scoring")
def train_lead_scoring(
    payload: LeadScoringTrainRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return execute_lead_scoring_training(db, payload, user_id=user_id)
