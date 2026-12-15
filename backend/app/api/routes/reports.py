"""Experiment summary reports and CSV/PDF export endpoints."""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.services.report_service import (
    build_experiment_report_summary,
    export_experiments_csv,
    export_experiments_pdf,
)

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/experiments")
def get_experiment_reports(db: Session = Depends(get_db)):
    return build_experiment_report_summary(db)


@router.get("/export")
def export_reports(
    format: str = Query(default="csv", pattern="^(csv|pdf)$"),
    db: Session = Depends(get_db),
):
    if format == "pdf":
        pdf_bytes = export_experiments_pdf(db)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=mlflow_experiment_report.pdf"
            },
        )

    csv_text = export_experiments_csv(db)
    return Response(
        content=csv_text,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=mlflow_experiment_report.csv"
        },
    )
