"""Artifact listing and file download endpoints."""
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.database.connection import get_db
from backend.app.services.artifact_service import get_artifact_file_path, list_artifacts

router = APIRouter(prefix="/api/artifacts", tags=["Artifacts"])


@router.get("")
def get_artifacts(db: Session = Depends(get_db)):
    items = list_artifacts(db)
    return {"artifacts": items, "total": len(items)}


@router.get("/{artifact_id}/download")
def download_artifact(artifact_id: int, db: Session = Depends(get_db)):
    file_path = get_artifact_file_path(db, artifact_id)
    return FileResponse(
        path=str(file_path),
        filename=file_path.name,
        media_type="application/octet-stream",
    )
