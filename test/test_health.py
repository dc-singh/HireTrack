from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_is_ok():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_ready_reports_database():
    r = client.get("/ready")
    assert r.status_code == 200
    assert r.json()["database"] == "ok"