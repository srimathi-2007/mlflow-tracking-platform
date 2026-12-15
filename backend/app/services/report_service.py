"""Experiment report generation (JSON summary, CSV export, and ReportLab PDF export)."""
import csv
import io
from datetime import datetime, timezone
from typing import Any, Dict, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.orm import Session, joinedload

from backend.app.database.models import Experiment, ExperimentRun, RegisteredModel


def build_experiment_report_summary(db: Session) -> Dict[str, Any]:
    experiments = db.query(Experiment).options(joinedload(Experiment.runs)).all()
    runs = (
        db.query(ExperimentRun)
        .options(joinedload(ExperimentRun.metrics), joinedload(ExperimentRun.experiment))
        .order_by(ExperimentRun.started_at.desc())
        .all()
    )
    models = db.query(RegisteredModel).all()

    run_rows = []
    for r in runs:
        metrics_map = {m.key: m.value for m in (r.metrics or [])}
        run_rows.append(
            {
                "run_id": r.run_id,
                "experiment_name": r.experiment.name if r.experiment else "",
                "task_type": r.experiment.task_type if r.experiment else "",
                "algorithm": r.algorithm,
                "dataset_name": r.dataset_name,
                "status": r.status,
                "primary_metric_name": r.primary_metric_name,
                "primary_metric_value": r.primary_metric_value,
                "execution_time": r.execution_time,
                "metrics": metrics_map,
                "started_at": r.started_at.isoformat(),
            }
        )

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_experiments": len(experiments),
            "total_runs": len(runs),
            "total_registered_models": len(models),
        },
        "runs": run_rows,
    }


def export_experiments_csv(db: Session) -> str:
    report = build_experiment_report_summary(db)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "Run ID",
            "Experiment",
            "Task Type",
            "Algorithm",
            "Dataset",
            "Status",
            "Primary Metric",
            "Primary Score",
            "Execution Time (s)",
            "Started At",
        ]
    )
    for r in report["runs"]:
        writer.writerow(
            [
                r["run_id"],
                r["experiment_name"],
                r["task_type"],
                r["algorithm"],
                r["dataset_name"],
                r["status"],
                r["primary_metric_name"] or "",
                r["primary_metric_value"] if r["primary_metric_value"] is not None else "",
                r["execution_time"],
                r["started_at"],
            ]
        )
    return output.getvalue()


def export_experiments_pdf(db: Session) -> bytes:
    report = build_experiment_report_summary(db)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="MLflow Experiment Tracking Report")
    styles = getSampleStyleSheet()
    elements: List[Any] = []

    elements.append(Paragraph("MLflow Experiment Tracking Platform - Report", styles["Title"]))
    elements.append(
        Paragraph(f"Generated at: {report['generated_at']}", styles["Normal"])
    )
    elements.append(Spacer(1, 12))

    s = report["summary"]
    elements.append(
        Paragraph(
            f"Total Experiments: <b>{s['total_experiments']}</b> | "
            f"Total Runs: <b>{s['total_runs']}</b> | "
            f"Registered Models: <b>{s['total_registered_models']}</b>",
            styles["Normal"],
        )
    )
    elements.append(Spacer(1, 16))

    table_data = [
        ["Run ID", "Experiment", "Algorithm", "Metric", "Score", "Time (s)"]
    ]
    for r in report["runs"][:30]:
        score_str = (
            f"{r['primary_metric_value']:.4f}"
            if r["primary_metric_value"] is not None
            else "N/A"
        )
        table_data.append(
            [
                r["run_id"][:10],
                (r["experiment_name"] or "")[:22],
                (r["algorithm"] or "")[:22],
                r["primary_metric_name"] or "-",
                score_str,
                f"{r['execution_time']:.3f}",
            ]
        )

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(table)
    doc.build(elements)
    return buffer.getvalue()
