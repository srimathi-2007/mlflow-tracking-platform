# MLflow Experiment Tracking Platform & CRM Lead Scoring

A full-stack MLOps platform for tracking, comparing, visualizing, and registering machine learning experiments using **MLflow**, **FastAPI**, **SQLAlchemy**, **Scikit-learn**, and **React + Tailwind CSS** — including an end-to-end **CRM Lead Scoring** pipeline (`ROC-AUC = 0.8537 >= 0.78`) with a Jupyter Notebook, feature-importance visualization, and scored leads export.

- **Live Deployed Demo (HTTPS)**: https://mlflow-tracking-platform.onrender.com
- **Demo Credentials**: `admin@mlflowplatform.ai` / `Admin@123`

---

## Key Features & Deliverables

- **Authentication-First Flow**: JWT-secured login and registration redirecting to the Main Overview Dashboard.
- **4 Real MLflow-Tracked Experiments**:
  1. **CRM Lead Scoring** (`ml_models/experiments/experiment_04_lead_scoring.py`, `ml_models/datasets/crm_leads.csv`):
     - Preprocesses 1,500 B2B CRM leads (missing-value imputation, one-hot categorical encoding, stratified 80/20 split, standardization).
     - Trains `LogisticRegression` (**ROC-AUC = 0.8537**, Accuracy = 0.8067) and `RandomForestClassifier` (**ROC-AUC = 0.8214**).
     - Exports ranked lead predictions to [`outputs/scored_leads.csv`](outputs/scored_leads.csv) (`Hot`/`Warm`/`Cold` tiers) and feature importances to [`outputs/feature_importance.png`](outputs/feature_importance.png).
     - Full interactive walkthrough in [`notebooks/lead_scoring_pipeline.ipynb`](notebooks/lead_scoring_pipeline.ipynb).
  2. **Iris Classification** (`LogisticRegression`, `RandomForestClassifier`, `DecisionTreeClassifier`) — Accuracy, Precision, Recall, F1-score.
  3. **California Housing Regression** (`LinearRegression`, `RandomForestRegressor`) — MAE, MSE, RMSE, R² Score.
  4. **Synthetic K-Means Clustering** (`KMeans`) — Silhouette Score, Inertia, Davies-Bouldin, Calinski-Harabasz.
- **Live MLflow Integration & Model Registry**: Logs parameters, metrics, tags, serialized `.joblib` models, evaluation JSONs, feature-importance plots, and scored CSV artifacts; registers winning models and transitions stages (`Staging`, `Production`, `Archived`).
- **11+ Interactive SaaS Dashboards**: Main Overview, Experiment Tracking, Run & Create, Run Details, Model Comparison (with parameter diffs), Model Registry, Analytics Leaderboard, CSV Dataset Upload & Missing-Value Analysis, Artifact Downloads, System Monitoring, CSV/PDF Report Exports, and Dark/Light Settings.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Frontend** | React 18, Vite, Tailwind CSS, React Router, Axios, Recharts, Lucide React |
| **Backend** | Python 3.11+, FastAPI, Uvicorn, Pydantic, ReportLab |
| **ML & Tracking** | MLflow Tracking Server & Model Registry, Scikit-learn, Pandas, NumPy, Matplotlib, Joblib |
| **Database** | SQLAlchemy ORM (10 relational tables), SQLite (dev), PostgreSQL-ready |
| **Notebooks & Tests** | Jupyter Notebook (`.ipynb`), Pytest (`testing/` & `backend/tests/`), Docker, Render |

---

## Project Structure

```text
mlflow-tracking-platform/
├── notebooks/
│   └── lead_scoring_pipeline.ipynb        # Executed CRM Lead Scoring notebook (AUC >= 0.78)
├── outputs/
│   ├── feature_importance.png             # Top lead-scoring feature importance chart
│   └── scored_leads.csv                   # Ranked CRM leads with probability & Hot/Warm/Cold tier
├── frontend/                              # React + Vite + Tailwind CSS application
├── backend/                               # FastAPI REST API, services, MLflow wrappers, tests
├── ml_models/
│   ├── datasets/                          # crm_leads.csv, iris_dataset.csv, housing_regression.csv, synthetic_clustering.csv
│   ├── experiments/                       # Classification, Regression, Clustering & Lead Scoring pipelines
│   ├── preprocessing/                     # Data cleaning, feature engineering, scaling
│   └── evaluation/                        # Evaluation metrics & diagnostics
├── testing/                               # Standalone ML pipeline & API integration test suite
├── mlflow/                                # MLflow config, artifacts store, Docker Compose
├── database/                              # SQLite init script & SQL schema migrations
├── documentation/                         # Architecture, API reference, installation, user guide
├── Dockerfile                             # Single-container production build (SPA + FastAPI + MLflow)
├── render.yaml                            # Render Blueprint (Free Docker Web Service)
├── docker-compose.yml
├── requirements.txt
└── package.json
```

---

## Quick Start (Local Development)

### 1. Install Dependencies & Initialize Database
```powershell
pip install -r requirements.txt
python database/init_db.py
npm --prefix frontend install
```

### 2. Run the Lead Scoring Experiment (CLI / Notebook)
```powershell
python -m ml_models.experiments.experiment_04_lead_scoring
```

### 3. Run All 3 Services Locally (3 Terminals)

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

---

## Cloud Deployment (Render / Docker)

- **Render Blueprint**: Connect this repository on Render (`render.yaml` + multi-stage `Dockerfile`) to deploy the React SPA, FastAPI backend, SQLite/PostgreSQL storage, and MLflow pipelines together over HTTPS (`https://mlflow-tracking-platform.onrender.com`).
- **Docker Compose**:
  ```powershell
  docker compose up --build
  ```

---

## Running Tests

```powershell
python -m pytest testing backend/tests -v
npm --prefix frontend run build
```

---

## Documentation
- [Architecture Overview](documentation/ARCHITECTURE.md)
- [API Documentation](documentation/API_DOCUMENTATION.md)
- [Installation Guide](documentation/INSTALLATION.md)
- [User Guide](documentation/USER_GUIDE.md)
