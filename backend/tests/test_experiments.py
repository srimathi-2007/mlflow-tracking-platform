"""Integration tests for MLflow experiment creation, ML training, and run comparison."""
import uuid
from fastapi.testclient import TestClient
from backend.app.main import app


def test_create_list_delete_experiment():
    unique_name = f"Test_Exp_{uuid.uuid4().hex[:8]}"
    with TestClient(app) as c:
        create_resp = c.post(
            "/api/experiments",
            json={
                "name": unique_name,
                "description": "Automated pytest experiment",
                "task_type": "classification",
            },
        )
        assert create_resp.status_code == 201
        exp_id = create_resp.json()["id"]

        list_resp = c.get("/api/experiments")
        assert list_resp.status_code == 200
        assert any(e["name"] == unique_name for e in list_resp.json()["experiments"])

        detail_resp = c.get(f"/api/experiments/{exp_id}")
        assert detail_resp.status_code == 200
        assert detail_resp.json()["name"] == unique_name

        del_resp = c.delete(f"/api/experiments/{exp_id}")
        assert del_resp.status_code == 200


def test_run_classification_regression_clustering_and_compare():
    with TestClient(app) as c:
        cls_resp = c.post(
            "/api/ml/train/classification",
            json={"experiment_name": f"Pytest_Iris_{uuid.uuid4().hex[:6]}"},
        )
        assert cls_resp.status_code == 200
        cls_runs = cls_resp.json()["runs"]
        assert len(cls_runs) == 3
        for r in cls_runs:
            assert "accuracy" in r["metrics"]
            assert r["metrics"]["accuracy"] > 0.7

        reg_resp = c.post(
            "/api/ml/train/regression",
            json={"experiment_name": f"Pytest_Housing_{uuid.uuid4().hex[:6]}"},
        )
        assert reg_resp.status_code == 200
        reg_runs = reg_resp.json()["runs"]
        assert len(reg_runs) == 2
        assert "r2_score" in reg_runs[0]["metrics"]

        clu_resp = c.post(
            "/api/ml/train/clustering",
            json={"experiment_name": f"Pytest_Cluster_{uuid.uuid4().hex[:6]}", "n_clusters": 4},
        )
        assert clu_resp.status_code == 200
        clu_runs = clu_resp.json()["runs"]
        assert len(clu_runs) == 1
        assert "silhouette_score" in clu_runs[0]["metrics"]

        # Compare the 3 classification runs
        run_ids = [r["run_id"] for r in cls_runs]
        cmp_resp = c.post("/api/runs/compare", json={"run_ids": run_ids})
        assert cmp_resp.status_code == 200
        assert cmp_resp.json()["best_run_id"] in run_ids
