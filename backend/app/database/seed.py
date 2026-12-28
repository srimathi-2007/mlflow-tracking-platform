"""Database initialization and initial user/dataset seeding."""
import json
from pathlib import Path
import pandas as pd
from sklearn.datasets import load_iris, fetch_california_housing, make_blobs
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.logging import logger
from backend.app.core.security import get_password_hash
from backend.app.database.connection import Base, engine
from backend.app.database.models import ActivityLog, Dataset, User


def create_tables() -> None:
    """Create all ORM tables if they do not exist."""
    Base.metadata.create_all(bind=engine)


def seed_default_user(db: Session) -> User:
    """Ensure a default admin/ML engineer account exists for quick platform access."""
    user = db.query(User).filter(User.email == "admin@mlflowplatform.ai").first()
    if not user:
        user = User(
            username="mlops_admin",
            email="admin@mlflowplatform.ai",
            full_name="Alex Rivera",
            role="Lead MLOps Engineer",
            hashed_password=get_password_hash("Admin@123"),
            is_active=True,
            theme_preference="dark",
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        db.add(
            ActivityLog(
                user_id=user.id,
                action="SYSTEM_INITIALIZED",
                entity_type="user",
                entity_id=str(user.id),
                details="Initialized default MLOps administrator user.",
                status="success",
            )
        )
        db.commit()
        logger.info("Seeded default user admin@mlflowplatform.ai")
    return user


def _save_builtin_dataset(
    db: Session,
    name: str,
    filename: str,
    df: pd.DataFrame,
    description: str,
) -> None:
    existing = db.query(Dataset).filter(Dataset.name == name).first()
    if existing:
        return

    datasets_dir = Path(settings.DATASETS_DIR)
    datasets_dir.mkdir(parents=True, exist_ok=True)
    file_path = datasets_dir / filename
    df.to_csv(file_path, index=False)

    columns_meta = [
        {"name": str(col), "dtype": str(df[col].dtype), "non_null": int(df[col].notna().sum())}
        for col in df.columns
    ]
    missing_summary = {str(col): int(df[col].isna().sum()) for col in df.columns}
    preview = df.head(10).fillna("").to_dict(orient="records")

    dataset = Dataset(
        name=name,
        filename=filename,
        file_path=str(file_path),
        file_size_bytes=file_path.stat().st_size,
        num_rows=int(df.shape[0]),
        num_columns=int(df.shape[1]),
        missing_values_count=int(df.isna().sum().sum()),
        columns_json=json.dumps(columns_meta),
        missing_summary_json=json.dumps(missing_summary),
        preview_json=json.dumps(preview),
        description=description,
        uploaded_by="system",
    )
    db.add(dataset)
    db.commit()


def seed_builtin_datasets(db: Session) -> None:
    """Persist built-in datasets for Iris, Housing Regression, and Synthetic Clustering."""
    iris = load_iris(as_frame=True)
    iris_df = iris.frame.copy()
    iris_df["species"] = iris_df["target"].map(lambda idx: iris.target_names[idx])
    _save_builtin_dataset(
        db,
        name="Iris Classification Dataset",
        filename="iris_dataset.csv",
        df=iris_df,
        description="Classic 3-class botanical classification dataset (150 samples, 4 features).",
    )

    try:
        housing = fetch_california_housing(as_frame=True)
        housing_df = housing.frame.head(2000).copy()
        housing_desc = "California Housing regression dataset (2,000-row curated sample, 8 features)."
    except Exception:
        from sklearn.datasets import make_regression

        X, y = make_regression(n_samples=1000, n_features=8, noise=12.5, random_state=42)
        cols = [f"feature_{i+1}" for i in range(8)]
        housing_df = pd.DataFrame(X, columns=cols)
        housing_df["MedHouseVal"] = y
        housing_desc = "Synthetic housing regression dataset (1,000 samples, 8 features)."

    _save_builtin_dataset(
        db,
        name="Housing Regression Dataset",
        filename="housing_regression.csv",
        df=housing_df,
        description=housing_desc,
    )

    X_blob, y_blob = make_blobs(n_samples=500, centers=4, n_features=4, cluster_std=1.2, random_state=42)
    cluster_df = pd.DataFrame(X_blob, columns=["feature_1", "feature_2", "feature_3", "feature_4"])
    cluster_df["true_cluster"] = y_blob
    _save_builtin_dataset(
        db,
        name="Synthetic Clustering Dataset",
        filename="synthetic_clustering.csv",
        df=cluster_df,
        description="Synthetic multi-cluster dataset generated with make_blobs (500 samples, 4 features).",
    )

    crm_path = Path(settings.DATASETS_DIR) / "crm_leads.csv"
    if crm_path.exists():
        crm_df = pd.read_csv(crm_path)
        _save_builtin_dataset(
            db,
            name="CRM Lead Scoring Dataset",
            filename="crm_leads.csv",
            df=crm_df,
            description="B2B CRM lead-scoring dataset (1,500 leads with engagement, budget, seniority & conversion target).",
        )


def seed_database(db: Session) -> None:
    """Create tables and seed initial user & datasets."""
    create_tables()
    seed_default_user(db)
    seed_builtin_datasets(db)
