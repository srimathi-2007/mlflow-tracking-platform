"""Metric query endpoints across runs."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from backend.app.database.connection import get_db
from backend.app.database.models import Metric

router = APIRouter(prefix="/api/metrics", tags=["Metrics"])


@router.get("")
def list_metrics(
    run_id: Optional[str] = Query(default=None),
    key: Optional[str] = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    query = db.query(Metric).options(joinedload(Metric.run))
    if key:
        query = query.filter(Metric.key == key)
    if run_id:
        query = query.filter(Metric.run.has(run_id=run_id))

    rows = query.order_by(Metric.timestamp.desc()).limit(limit).all()
    return {
        "metrics": [
            {
                "id": m.id,
                "run_id": m.run.run_id if m.run else "",
                "algorithm": m.run.algorithm if m.run else "",
                "key": m.key,
                "value": m.value,
                "step": m.step,
                "timestamp": m.timestamp,
            }
            for m in rows
        ]
    }
