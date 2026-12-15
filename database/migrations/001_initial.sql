-- Initial PostgreSQL/SQLite compatible reference schema for MLflow Experiment Tracking Platform

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    full_name VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'ML Engineer',
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    theme_preference VARCHAR(20) NOT NULL DEFAULT 'dark',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mlflow_experiment_id VARCHAR(128) UNIQUE,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    task_type VARCHAR(50) NOT NULL DEFAULT 'classification',
    status VARCHAR(50) NOT NULL DEFAULT 'active',
    tags TEXT DEFAULT '{}',
    owner_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS experiment_runs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id VARCHAR(128) NOT NULL UNIQUE,
    experiment_id INTEGER NOT NULL REFERENCES experiments(id) ON DELETE CASCADE,
    run_name VARCHAR(255) NOT NULL,
    algorithm VARCHAR(120) NOT NULL,
    dataset_name VARCHAR(120) NOT NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'FINISHED',
    execution_time REAL NOT NULL DEFAULT 0.0,
    primary_metric_name VARCHAR(80),
    primary_metric_value REAL,
    tags TEXT DEFAULT '{}',
    logs TEXT DEFAULT '',
    model_uri VARCHAR(500),
    artifact_uri VARCHAR(500),
    started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS parameters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_db_id INTEGER NOT NULL REFERENCES experiment_runs(id) ON DELETE CASCADE,
    key VARCHAR(150) NOT NULL,
    value VARCHAR(500) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS metrics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_db_id INTEGER NOT NULL REFERENCES experiment_runs(id) ON DELETE CASCADE,
    key VARCHAR(150) NOT NULL,
    value REAL NOT NULL,
    step INTEGER NOT NULL DEFAULT 0,
    timestamp TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS registered_models (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL UNIQUE,
    description TEXT,
    task_type VARCHAR(50) NOT NULL DEFAULT 'classification',
    latest_version INTEGER NOT NULL DEFAULT 1,
    best_metric_name VARCHAR(80),
    best_metric_value REAL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS model_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    registered_model_id INTEGER NOT NULL REFERENCES registered_models(id) ON DELETE CASCADE,
    version INTEGER NOT NULL,
    run_db_id INTEGER REFERENCES experiment_runs(id) ON DELETE SET NULL,
    mlflow_run_id VARCHAR(128),
    stage VARCHAR(50) NOT NULL DEFAULT 'Staging',
    status VARCHAR(50) NOT NULL DEFAULT 'READY',
    algorithm VARCHAR(120),
    accuracy_or_score REAL,
    metric_name VARCHAR(80),
    source_uri VARCHAR(500),
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS datasets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size_bytes INTEGER NOT NULL DEFAULT 0,
    num_rows INTEGER NOT NULL DEFAULT 0,
    num_columns INTEGER NOT NULL DEFAULT 0,
    missing_values_count INTEGER NOT NULL DEFAULT 0,
    columns_json TEXT NOT NULL DEFAULT '[]',
    missing_summary_json TEXT NOT NULL DEFAULT '{}',
    preview_json TEXT NOT NULL DEFAULT '[]',
    description TEXT,
    uploaded_by VARCHAR(120) NOT NULL DEFAULT 'admin',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS artifacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_db_id INTEGER NOT NULL REFERENCES experiment_runs(id) ON DELETE CASCADE,
    mlflow_run_id VARCHAR(128) NOT NULL,
    name VARCHAR(255) NOT NULL,
    artifact_type VARCHAR(80) NOT NULL DEFAULT 'model',
    file_path VARCHAR(500) NOT NULL,
    storage_uri VARCHAR(500) NOT NULL,
    file_size_bytes INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action VARCHAR(120) NOT NULL,
    entity_type VARCHAR(80) NOT NULL,
    entity_id VARCHAR(128),
    details TEXT,
    status VARCHAR(40) NOT NULL DEFAULT 'success',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
