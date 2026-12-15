"""Artifact listing and safe download resolution service."""
from pathlib import Path
from typing import Any, Dict, List
from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from backend.app.database.models import Artifact


def list_artifacts(db: Session) -> List[Dict[str, Any]]:
    artifacts = (
        db.query(Artifact)
        .options(joinedload(Artifact.run))
        .order_by(Artifact.created_at.desc())
        .all()
    )
    return [
        {
            "id": a.id,
            "run_db_id": a.run_db_id,
            "mlflow_run_id": a.mlflow_run_id,
            "run_name": a.run.run_name if a.run else "",
            "algorithm": a.run.algorithm if a.run else "",
            "name": a.name,
            "artifact_type": a.artifact_type,
            "file_path": a.file_path,
            "storage_uri": a.storage_uri,
            "file_size_bytes": a.file_size_bytes,
            "created_at": a.created_at,
        }
        for a in artifacts
    ]


def get_artifact_file_path(db: Session, artifact_id: int) -> Path:
    artifact = db.query(Artifact).filter(Artifact.id == artifact_id).first()
    if not artifact:
        raise HTTPException(status_code=404, detail="Artifact not found.")
    path = Path(artifact.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Artifact file no longer exists on disk.")
    return path
