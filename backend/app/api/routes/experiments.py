"""Experiment CRUD routes."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.core.security import get_optional_user
from backend.app.database.connection import get_db
from backend.app.database.models import User
from backend.app.database.schemas import ExperimentCreate
from backend.app.services.experiment_service import (
    create_experiment,
    delete_experiment,
    get_experiment_details,
    list_experiments,
)

router = APIRouter(prefix="/api/experiments", tags=["Experiments"])


@router.get("")
def get_experiments(
    search: Optional[str] = Query(default=None),
    task_type: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    db: Session = Depends(get_db),
):
    items = list_experiments(db, search=search, task_type=task_type, status_filter=status_filter)
    return {"experiments": items, "total": len(items)}


@router.post("", status_code=status.HTTP_201_CREATED)
def create_new_experiment(
    payload: ExperimentCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    owner_id = current_user.id if current_user else None
    return create_experiment(db, payload, owner_id=owner_id)


@router.get("/{experiment_id}")
def get_experiment(experiment_id: int, db: Session = Depends(get_db)):
    return get_experiment_details(db, experiment_id)


@router.delete("/{experiment_id}")
def remove_experiment(
    experiment_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return delete_experiment(db, experiment_id, user_id=user_id)
