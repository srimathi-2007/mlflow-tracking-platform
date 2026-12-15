"""Input validation helpers for datasets and ML configurations."""
from fastapi import HTTPException, UploadFile, status


ALLOWED_CSV_EXTENSIONS = (".csv",)


def validate_csv_upload(file: UploadFile) -> None:
    """Validate uploaded dataset file extension and filename."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must have a valid filename.",
        )
    if not file.filename.lower().endswith(ALLOWED_CSV_EXTENSIONS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only CSV (.csv) datasets are supported.",
        )
