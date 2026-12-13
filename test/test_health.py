from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_returns_service_name():
    r = client.get("/")
    assert r.status_code == 200
    assert "HireTrack" in r.json()["message"]


def test_health_is_ok():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"