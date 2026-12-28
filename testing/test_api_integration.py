"""Full-stack API, Analytics, Dataset, Monitoring, and PDF/CSV Report tests."""
import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.main import app


def test_full_platform_endpoints():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/api/dashboard/stats").status_code == 200
        assert client.get("/api/experiments").status_code == 200
        assert client.get("/api/runs").status_code == 200
        assert client.get("/api/models").status_code == 200
        assert client.get("/api/analytics/metrics").status_code == 200
        assert client.get("/api/analytics/performance").status_code == 200
        assert client.get("/api/datasets").status_code == 200
        assert client.get("/api/artifacts").status_code == 200
        assert client.get("/api/monitoring/status").status_code == 200
        assert client.get("/api/monitoring/logs").status_code == 200

        csv_res = client.get("/api/reports/export?format=csv")
        assert csv_res.status_code == 200
        assert "Run ID" in csv_res.text

        pdf_res = client.get("/api/reports/export?format=pdf")
        assert pdf_res.status_code == 200
        assert pdf_res.content[:4] == b"%PDF"
