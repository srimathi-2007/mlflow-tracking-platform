# Installation Guide

## Prerequisites
- Python 3.11+
- Node.js 20+ and npm

## Setup Steps
1. Copy `.env.example` to `.env` and adjust settings if using PostgreSQL.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Initialize the SQLite database:
   ```bash
   python database/init_db.py
   ```
4. Install frontend dependencies:
   ```bash
   cd frontend && npm install
   ```
5. Start the 3 services in separate terminals:
   - **MLflow Tracking Server**:
     `python -m mlflow server --backend-store-uri sqlite:///mlflow/mlflow_backend.db --default-artifact-root ./mlflow/artifacts --host 127.0.0.1 --port 5000`
   - **FastAPI Backend**:
     `uvicorn backend.app.main:app --host 127.0.0.1 --port 8000`
   - **React Frontend**:
     `npm --prefix frontend run dev`
