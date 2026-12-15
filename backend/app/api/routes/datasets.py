"""Dataset upload, inspection, missing-value analysis, and preview endpoints."""
import json
from pathlib import Path
from typing import Optional
import pandas as pd
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.core.security import get_optional_user
from backend.app.database.connection import get_db
from backend.app.database.models import ActivityLog, Dataset, User
from backend.app.utils.helpers import safe_json_loads
from backend.app.utils.validators import validate_csv_upload

router = APIRouter(prefix="/api/datasets", tags=["Datasets"])


def _serialize_dataset(ds: Dataset) -> dict:
    return {
        "id": ds.id,
        "name": ds.name,
        "filename": ds.filename,
        "file_size_bytes": ds.file_size_bytes,
        "num_rows": ds.num_rows,
        "num_columns": ds.num_columns,
        "missing_values_count": ds.missing_values_count,
        "columns": safe_json_loads(ds.columns_json, []),
        "missing_summary": safe_json_loads(ds.missing_summary_json, {}),
        "preview": safe_json_loads(ds.preview_json, []),
        "description": ds.description or "",
        "uploaded_by": ds.uploaded_by,
        "created_at": ds.created_at,
    }


@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return {"datasets": [_serialize_dataset(d) for d in datasets], "total": len(datasets)}


@router.get("/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    ds = db.query(Dataset).filter(Dataset.id == dataset_id).first()
    if not ds:
        raise HTTPException(status_code=404, detail=f"Dataset {dataset_id} not found.")
    return _serialize_dataset(ds)


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_dataset(
    file: UploadFile = File(...),
    name: Optional[str] = Form(default=None),
    description: Optional[str] = Form(default=""),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    validate_csv_upload(file)
    datasets_dir = Path(settings.DATASETS_DIR)
    datasets_dir.mkdir(parents=True, exist_ok=True)

    safe_filename = Path(file.filename).name
    dest_path = datasets_dir / safe_filename
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded CSV file is empty.")

    dest_path.write_bytes(content)

    try:
        df = pd.read_csv(dest_path)
    except Exception as exc:
        dest_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail=f"Invalid CSV format: {exc}")

    if df.empty or len(df.columns) == 0:
        dest_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="CSV dataset contains no rows or columns.")

    columns_meta = [
        {"name": str(col), "dtype": str(df[col].dtype), "non_null": int(df[col].notna().sum())}
        for col in df.columns
    ]
    missing_summary = {str(col): int(df[col].isna().sum()) for col in df.columns}
    preview = df.head(15).fillna("").to_dict(orient="records")

    uploader = current_user.username if current_user else "mlops_admin"
    ds = Dataset(
        name=(name or Path(safe_filename).stem).strip(),
        filename=safe_filename,
        file_path=str(dest_path),
        file_size_bytes=len(content),
        num_rows=int(df.shape[0]),
        num_columns=int(df.shape[1]),
        missing_values_count=int(df.isna().sum().sum()),
        columns_json=json.dumps(columns_meta),
        missing_summary_json=json.dumps(missing_summary),
        preview_json=json.dumps(preview),
        description=description or f"Uploaded CSV dataset ({df.shape[0]} rows, {df.shape[1]} columns)",
        uploaded_by=uploader,
    )
    db.add(ds)
    db.add(
        ActivityLog(
            user_id=current_user.id if current_user else None,
            action="DATASET_UPLOADED",
            entity_type="dataset",
            entity_id=safe_filename,
            details=f"Uploaded dataset '{ds.name}' ({ds.num_rows}x{ds.num_columns}).",
            status="success",
        )
    )
    db.commit()
    db.refresh(ds)
    logger.info(f"Uploaded dataset '{ds.name}' ({safe_filename})")
    return _serialize_dataset(ds)
