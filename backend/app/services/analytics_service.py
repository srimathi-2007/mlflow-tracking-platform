"""Dashboard KPIs and Analytics aggregations computed from real MLflow/DB runs."""
from collections import defaultdict
from typing import Any, Dict, List
from sqlalchemy.orm import Session, joinedload

from backend.app.database.models import (
    ActivityLog,
    Artifact,
    Dataset,
    Experiment,
    ExperimentRun,
    RegisteredModel,
)


def get_dashboard_stats(db: Session) -> Dict[str, Any]:
    experiments = db.query(Experiment).all()
    runs = (
        db.query(ExperimentRun)
        .options(joinedload(ExperimentRun.metrics), joinedload(ExperimentRun.experiment))
        .order_by(ExperimentRun.started_at.desc())
        .all()
    )
    models = db.query(RegisteredModel).all()
    datasets_count = db.query(Dataset).count()
    artifacts_count = db.query(Artifact).count()

    classification_runs = [
        r for r in runs if r.primary_metric_name == "accuracy" and r.primary_metric_value is not None
    ]
    best_accuracy = (
        max(r.primary_metric_value for r in classification_runs)
        if classification_runs
        else 0.0
    )

    # Best overall run per task
    best_model_summary = None
    if classification_runs:
        top = max(classification_runs, key=lambda r: r.primary_metric_value)
        best_model_summary = {
            "run_id": top.run_id,
            "algorithm": top.algorithm,
            "accuracy": top.primary_metric_value,
            "experiment_name": top.experiment.name if top.experiment else "",
        }
    elif runs:
        scored = [r for r in runs if r.primary_metric_value is not None]
        if scored:
            top = max(scored, key=lambda r: r.primary_metric_value)
            best_model_summary = {
                "run_id": top.run_id,
                "algorithm": top.algorithm,
                "score": top.primary_metric_value,
                "metric_name": top.primary_metric_name,
                "experiment_name": top.experiment.name if top.experiment else "",
            }

    # Weekly/daily activity breakdown
    daily_counts: Dict[str, Dict[str, Any]] = defaultdict(lambda: {"runs": 0, "avg_score": []})
    for r in runs:
        day_label = r.started_at.strftime("%Y-%m-%d")
        daily_counts[day_label]["runs"] += 1
        if r.primary_metric_value is not None:
            daily_counts[day_label]["avg_score"].append(r.primary_metric_value)

    activity_series = [
        {
            "date": day,
            "runs": info["runs"],
            "avg_score": round(sum(info["avg_score"]) / len(info["avg_score"]), 4)
            if info["avg_score"]
            else 0.0,
        }
        for day, info in sorted(daily_counts.items())
    ]

    # Model performance overview across algorithms
    algo_perf: Dict[str, List[float]] = defaultdict(list)
    for r in runs:
        if r.primary_metric_value is not None:
            algo_perf[r.algorithm].append(r.primary_metric_value)

    performance_overview = [
        {
            "algorithm": algo,
            "runs": len(vals),
            "best_score": round(max(vals), 4),
            "avg_score": round(sum(vals) / len(vals), 4),
        }
        for algo, vals in algo_perf.items()
    ]

    return {
        "total_experiments": len(experiments),
        "active_experiments": sum(1 for e in experiments if e.status == "active"),
        "total_runs": len(runs),
        "completed_runs": sum(1 for r in runs if r.status == "FINISHED"),
        "failed_runs": sum(1 for r in runs if r.status == "FAILED"),
        "total_registered_models": len(models),
        "total_datasets": datasets_count,
        "total_artifacts": artifacts_count,
        "best_model_accuracy": round(best_accuracy, 4),
        "best_model_summary": best_model_summary,
        "activity_series": activity_series,
        "performance_overview": performance_overview,
    }


def get_recent_activity(db: Session, limit: int = 20) -> List[Dict[str, Any]]:
    logs = db.query(ActivityLog).order_by(ActivityLog.created_at.desc()).limit(limit).all()
    return [
        {
            "id": log.id,
            "action": log.action,
            "entity_type": log.entity_type,
            "entity_id": log.entity_id,
            "details": log.details,
            "status": log.status,
            "created_at": log.created_at,
        }
        for log in logs
    ]


def get_analytics_metrics(db: Session) -> Dict[str, Any]:
    runs = (
        db.query(ExperimentRun)
        .options(joinedload(ExperimentRun.metrics), joinedload(ExperimentRun.experiment))
        .order_by(ExperimentRun.started_at.asc())
        .all()
    )

    accuracy_trends = []
    precision_recall_f1 = []
    training_durations = []
    timeline = defaultdict(int)

    for r in runs:
        metrics_map = {m.key: m.value for m in (r.metrics or [])}
        short_id = r.run_id[:8]
        label = f"{r.algorithm} ({short_id})"

        if "accuracy" in metrics_map:
            accuracy_trends.append(
                {
                    "run_id": r.run_id,
                    "label": label,
                    "algorithm": r.algorithm,
                    "accuracy": round(metrics_map["accuracy"], 4),
                    "timestamp": r.started_at.isoformat(),
                }
            )
            precision_recall_f1.append(
                {
                    "run_id": r.run_id,
                    "label": label,
                    "algorithm": r.algorithm,
                    "accuracy": round(metrics_map.get("accuracy", 0.0), 4),
                    "precision": round(metrics_map.get("precision", 0.0), 4),
                    "recall": round(metrics_map.get("recall", 0.0), 4),
                    "f1_score": round(metrics_map.get("f1_score", 0.0), 4),
                }
            )

        training_durations.append(
            {
                "run_id": r.run_id,
                "label": label,
                "algorithm": r.algorithm,
                "execution_time": round(r.execution_time, 4),
                "task_type": r.experiment.task_type if r.experiment else "unknown",
            }
        )
        timeline[r.started_at.strftime("%Y-%m-%d")] += 1

    return {
        "accuracy_trends": accuracy_trends,
        "precision_recall_f1": precision_recall_f1,
        "training_durations": training_durations,
        "activity_timeline": [{"date": d, "runs": c} for d, c in sorted(timeline.items())],
    }


def get_performance_leaderboard(db: Session) -> Dict[str, Any]:
    runs = (
        db.query(ExperimentRun)
        .options(joinedload(ExperimentRun.metrics), joinedload(ExperimentRun.experiment))
        .all()
    )

    leaderboard = []
    distribution = defaultdict(int)

    for r in runs:
        metrics_map = {m.key: m.value for m in (r.metrics or [])}
        task = r.experiment.task_type if r.experiment else "unknown"
        distribution[task] += 1
        leaderboard.append(
            {
                "run_id": r.run_id,
                "run_name": r.run_name,
                "experiment_name": r.experiment.name if r.experiment else "",
                "task_type": task,
                "algorithm": r.algorithm,
                "dataset_name": r.dataset_name,
                "primary_metric_name": r.primary_metric_name,
                "primary_metric_value": r.primary_metric_value,
                "execution_time": r.execution_time,
                "metrics": metrics_map,
                "started_at": r.started_at.isoformat(),
            }
        )

    leaderboard.sort(
        key=lambda item: (item["primary_metric_value"] if item["primary_metric_value"] is not None else -9999.0),
        reverse=True,
    )
    return {
        "leaderboard": leaderboard,
        "task_distribution": [{"task_type": k, "count": v} for k, v in distribution.items()],
    }
