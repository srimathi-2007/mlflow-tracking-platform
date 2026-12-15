"""Registered Models endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from backend.app.core.security import get_optional_user
from backend.app.database.connection import get_db
from backend.app.database.models import User
from backend.app.database.schemas import RegisterModelRequest, StageTransitionRequest
from backend.app.services.model_service import (
    get_registered_model,
    list_registered_models,
    register_model_from_run,
    update_model_stage,
)

router = APIRouter(prefix="/api/models", tags=["Models"])


@router.get("")
def get_models(
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    models = list_registered_models(db, search=search)
    return {"models": models, "total": len(models)}


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_model(
    payload: RegisterModelRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return register_model_from_run(db, payload, user_id=user_id)


@router.get("/{name}")
def get_model_details(name: str, db: Session = Depends(get_db)):
    return get_registered_model(db, name)


@router.post("/{name}/stage")
def transition_stage(
    name: str,
    payload: StageTransitionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    user_id = current_user.id if current_user else None
    return update_model_stage(db, name, payload.version, payload.stage, user_id=user_id)
