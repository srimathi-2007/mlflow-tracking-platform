# MLflow Experiment Tracking Platform

A full-stack, industry-style MLOps platform for tracking, comparing, visualizing, and registering machine learning experiments using **MLflow**, **FastAPI**, **SQLAlchemy**, **Scikit-learn**, and **React + Tailwind CSS**.

---

## Features

- **Authentication-First Flow**: JWT-secured login and registration redirecting straight to the Main Overview Dashboard (`admin@mlflowplatform.ai` / `Admin@123`).
- **3 Real MLflow-Tracked Experiments**:
  1. **Iris Classification** (`LogisticRegression`, `RandomForestClassifier`, `DecisionTreeClassifier`) — tracks Accuracy, Precision, Recall, and F1-score.
  2. **California Housing Regression** (`LinearRegression`, `RandomForestRegressor`) — tracks MAE, MSE, RMSE, and R² Score.
  3. **Synthetic K-Means Clustering** (`KMeans`) — tracks Silhouette Score, Inertia, Davies-Bouldin, and Calinski-Harabasz scores.
- **Live MLflow Integration & Model Registry**: Logs parameters, metrics, tags, serialized `.joblib` models, evaluation JSON artifacts, and MLflow sklearn models; supports registering the best model and transitioning versions (`None`, `Staging`, `Production`, `Archived`).
- **11+ Interactive SaaS Dashboards**:
  - Main Overview & Activity Feed
  - Experiment Tracking & Run Creation
  - Run Details & Logs Viewer
  - Side-by-Side Model Comparison & Parameter Diffs
  - Model Registry & Version Lifecycle
  - Analytics & Performance Leaderboard
  - Dataset Management (CSV upload, missing-value analysis, preview)
  - Artifact Management & File Downloads
  - System Monitoring & Error Logs
  - Experiment Reports (CSV & ReportLab PDF export)
  - Settings & User Profile (Dark / Light themes)
- **PostgreSQL-Ready SQLAlchemy Database**: 10 normalized tables (`users`, `experiments`, `experiment_runs`, `parameters`, `metrics`, `registered_models`, `model_versions`, `datasets`, `artifacts`, `activity_logs`) with SQLite default for local development.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide React |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic, ReportLab |
| **ML & Tracking** | MLflow Tracking Server & Model Registry, Scikit-learn, Pandas, NumPy, Joblib |
| **Database** | SQLAlchemy ORM, SQLite (dev), PostgreSQL-ready (`psycopg2-binary`, Alembic) |
| **DevOps & Tests** | Docker, Docker Compose, Pytest, REST API |

---

## Project Structure

```text
mlflow-tracking-platform/
├── frontend/               # React + Vite + Tailwind CSS application
├── backend/                # FastAPI REST API, services, MLflow wrappers, pytest suite
├── ml_models/              # Preprocessing, evaluation, training, and 3 ML experiments
├── mlflow/                 # MLflow config, artifacts store, standalone Docker Compose
├── database/               # SQLite initialization script & SQL schema migrations
├── documentation/          # Architecture, API reference, installation, and user guides
├── docker-compose.yml      # Multi-container orchestration (Postgres, MLflow, Backend, Frontend)
├── requirements.txt
└── package.json
```

---

## Quick Start (Local Development)

### 1. Install Dependencies
```powershell
pip install -r requirements.txt
python database/init_db.py
npm --prefix frontend install
```

### 2. Run All 3 Services (3 Separate Terminals)

**Terminal 1 — MLflow Tracking Server (`http://127.0.0.1:5000`)**
```powershell
python -m mlflow server --backend-store-uri sqlite:///mlflow/mlflow_backend.db --default-artifact-root ./mlflow/artifacts --serve-artifacts --workers 1 --host 127.0.0.1 --port 5000
```

**Terminal 2 — FastAPI Backend (`http://127.0.0.1:8000`)**
```powershell
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 3 — React Frontend (`http://127.0.0.1:5173`)**
```powershell
npm --prefix frontend run dev
```

### 3. Open the Platform
- **Web App**: http://127.0.0.1:5173 (Default login: `admin@mlflowplatform.ai` / `Admin@123`)
- **API Docs (Swagger)**: http://127.0.0.1:8000/docs
- **MLflow UI**: http://127.0.0.1:5000

---

## Running Tests & Docker

```powershell
# Run backend integration tests
python -m pytest backend/tests -v

# Build production frontend bundle
npm --prefix frontend run build

# Run full stack with Docker Compose
docker compose up --build
```

---

## Documentation
- [Architecture Overview](documentation/ARCHITECTURE.md)
- [API Documentation](documentation/API_DOCUMENTATION.md)
- [Installation Guide](documentation/INSTALLATION.md)
- [User Guide](documentation/USER_GUIDE.md)
