# MLflow Experiment Tracking Platform

A full-stack MLOps platform for tracking, comparing, visualizing, and registering machine learning experiments using **MLflow**, **FastAPI**, **SQLAlchemy**, **Scikit-learn**, and **React + Tailwind CSS**.

## Key Capabilities
- **3 Real ML Experiments**: Iris Classification (Logistic Regression, Random Forest, Decision Tree), California Housing Regression (Linear Regression, Random Forest Regressor), and Synthetic K-Means Clustering.
- **MLflow Tracking & Model Registry**: Live MLflow Tracking Server (`http://127.0.0.1:5000`) recording parameters, metrics, tags, joblib/JSON artifacts, sklearn models, and model versions.
- **10+ SaaS Dashboards**: Overview, Experiments, Run & Create, Run Details, Model Comparison, Model Registry, Analytics, Datasets, Artifacts, Monitoring, Reports (CSV & PDF), and Settings.
- **PostgreSQL-Ready Database**: SQLAlchemy ORM with 10 relational tables (`users`, `experiments`, `experiment_runs`, `parameters`, `metrics`, `registered_models`, `model_versions`, `datasets`, `artifacts`, `activity_logs`).

## Quick Links
- [Architecture Overview](./ARCHITECTURE.md)
- [API Documentation](./API_DOCUMENTATION.md)
- [Installation Guide](./INSTALLATION.md)
- [User Guide](./USER_GUIDE.md)
