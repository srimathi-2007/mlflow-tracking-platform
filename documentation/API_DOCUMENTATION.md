# REST API Documentation

Interactive Swagger documentation is available at `http://127.0.0.1:8000/docs`.

## Endpoints
- **Auth**: `POST /api/auth/login`, `POST /api/auth/register`, `GET /api/auth/profile`, `PUT /api/auth/profile`
- **Dashboard**: `GET /api/dashboard/stats`, `GET /api/dashboard/recent-activity`
- **Experiments**: `GET /api/experiments`, `POST /api/experiments`, `GET /api/experiments/{id}`, `DELETE /api/experiments/{id}`
- **Runs & ML Training**: `GET /api/runs`, `GET /api/runs/{run_id}`, `POST /api/runs/compare`, `POST /api/ml/train/classification`, `POST /api/ml/train/regression`, `POST /api/ml/train/clustering`
- **Models & Registry**: `GET /api/models`, `POST /api/models/register`, `GET /api/models/{name}`, `POST /api/models/{name}/stage`, `GET /api/registry/mlflow-models`
- **Analytics**: `GET /api/analytics/metrics`, `GET /api/analytics/performance`
- **Datasets**: `GET /api/datasets`, `GET /api/datasets/{id}`, `POST /api/datasets/upload`
- **Artifacts**: `GET /api/artifacts`, `GET /api/artifacts/{artifact_id}/download`
- **Reports**: `GET /api/reports/experiments`, `GET /api/reports/export?format=csv|pdf`
- **Monitoring**: `GET /api/monitoring/status`, `GET /api/monitoring/logs`
