"""API endpoint integration tests for auth, dashboard, datasets, analytics, monitoring, and reports."""
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_health_and_root():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"

    root_resp = client.get("/api")
    assert root_resp.status_code == 200
    assert "MLflow" in root_resp.json()["name"]

    home_resp = client.get("/")
    assert home_resp.status_code == 200


def test_auth_login_and_profile():
    with TestClient(app) as c:
        login_resp = c.post(
            "/api/auth/login",
            json={"email": "admin@mlflowplatform.ai", "password": "Admin@123"},
        )
        assert login_resp.status_code == 200
        token = login_resp.json()["access_token"]

        profile_resp = c.get(
            "/api/auth/profile",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert profile_resp.status_code == 200
        assert profile_resp.json()["email"] == "admin@mlflowplatform.ai"


def test_dashboard_datasets_monitoring_and_reports():
    with TestClient(app) as c:
        stats = c.get("/api/dashboard/stats")
        assert stats.status_code == 200
        assert "total_experiments" in stats.json()

        activity = c.get("/api/dashboard/recent-activity")
        assert activity.status_code == 200
        assert "activities" in activity.json()

        datasets = c.get("/api/datasets")
        assert datasets.status_code == 200
        assert datasets.json()["total"] >= 3

        monitoring = c.get("/api/monitoring/status")
        assert monitoring.status_code == 200
        assert monitoring.json()["api_status"] == "healthy"

        csv_export = c.get("/api/reports/export?format=csv")
        assert csv_export.status_code == 200
        assert "Run ID" in csv_export.text

        pdf_export = c.get("/api/reports/export?format=pdf")
        assert pdf_export.status_code == 200
        assert pdf_export.content[:4] == b"%PDF"
