"""Analytics and performance leaderboard endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.services.analytics_service import (
    get_analytics_metrics,
    get_performance_leaderboard,
)

router = APIRouter(prefix="/api/analytics", tags=["Analytics"])


@router.get("/metrics")
def analytics_metrics(db: Session = Depends(get_db)):
    return get_analytics_metrics(db)


@router.get("/performance")
def analytics_performance(db: Session = Depends(get_db)):
    return get_performance_leaderboard(db)
