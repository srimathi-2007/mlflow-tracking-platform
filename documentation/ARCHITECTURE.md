# System Architecture

## High-Level Components
1. **Frontend (React + Vite + Tailwind + Recharts)**: Single-page application communicating with FastAPI over REST (`/api/*`), featuring dark/light themes, collapsible sidebar, and real-time refresh.
2. **Backend (FastAPI + Pydantic + SQLAlchemy)**: Orchestrates ML training jobs, stores structured metadata across 10 ORM tables, serves CSV/PDF reports, and bridges MLflow client APIs.
3. **MLflow Tracking Server & Model Registry**: Persists experiment runs, hyperparameters, metrics, artifact binaries, and registered model versions.
4. **ML Pipelines (`ml_models/`)**: Modular preprocessing, evaluation, and training scripts for Classification, Regression, and Clustering.

## Data Flow
`React UI -> FastAPI Route -> Service Layer -> ML Pipeline + MLflow Client -> MLflow Server + SQLite/PostgreSQL`
