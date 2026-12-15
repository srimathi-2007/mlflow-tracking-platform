"""Tests for Model Registry registration, version tracking, and stage transitions."""
import uuid
from fastapi.testclient import TestClient
from backend.app.main import app


def test_model_registration_and_stage_transition():
    with TestClient(app) as c:
        train_resp = c.post(
            "/api/ml/train/classification",
            json={
                "experiment_name": f"Pytest_Reg_{uuid.uuid4().hex[:6]}",
                "algorithms": ["logistic_regression"],
            },
        )
        assert train_resp.status_code == 200
        run_id = train_resp.json()["runs"][0]["run_id"]

        model_name = f"Pytest_Iris_Model_{uuid.uuid4().hex[:6]}"
        reg_resp = c.post(
            "/api/models/register",
            json={
                "run_id": run_id,
                "model_name": model_name,
                "stage": "Staging",
                "description": "Pytest registered model",
            },
        )
        assert reg_resp.status_code == 201
        assert reg_resp.json()["name"] == model_name
        assert reg_resp.json()["versions"][0]["stage"] == "Staging"

        stage_resp = c.post(
            f"/api/models/{model_name}/stage",
            json={"version": 1, "stage": "Production"},
        )
        assert stage_resp.status_code == 200
        assert stage_resp.json()["versions"][0]["stage"] == "Production"

        list_resp = c.get("/api/models")
        assert list_resp.status_code == 200
        assert any(m["name"] == model_name for m in list_resp.json()["models"])
