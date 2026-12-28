# Multi-stage production Dockerfile (Frontend SPA + FastAPI Backend + MLflow + Scikit-learn)
FROM node:20-alpine AS frontend-builder
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
ENV VITE_API_BASE_URL=/api
RUN npm run build

FROM python:3.11-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    MLFLOW_DISABLE_AGENT_HINT=1 \
    PORT=8000

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY backend /app/backend
COPY ml_models /app/ml_models
COPY database /app/database
COPY mlflow /app/mlflow
COPY notebooks /app/notebooks
COPY outputs /app/outputs
COPY --from=frontend-builder /frontend/dist /app/frontend/dist

RUN mkdir -p /app/mlflow/artifacts /app/mlflow/mlruns /app/ml_models/saved_models /app/logs \
    && python database/init_db.py

EXPOSE 8000

CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
