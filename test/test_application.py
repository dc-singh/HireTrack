import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def make_user():
    email = f"test-{uuid.uuid4().hex[:8]}@example.com"
    pw = "secret-pass-1"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": pw, "full_name": "Test User"},
    )
    token = client.post(
        "/api/v1/auth/login", data={"username": email, "password": pw}
    ).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def sample_application():
    return {
        "company_name": "Acme Corp",
        "role_title": "Backend Developer",
        "source": "linkedin",
        "applied_on": "2026-12-20",
        "notes": "Applied via referral post",
    }


def test_create_application_201_no_user_id_leak():
    headers = make_user()
    r = client.post("/api/v1/applications", json=sample_application(), headers=headers)
    assert r.status_code == 201
    assert r.json()["status"] == "applied"
    assert "user_id" not in r.json()


def test_list_shows_only_my_applications():
    headers_a, headers_b = make_user(), make_user()
    client.post("/api/v1/applications", json=sample_application(), headers=headers_a)
    client.post("/api/v1/applications", json=sample_application(), headers=headers_b)
    r = client.get("/api/v1/applications", headers=headers_a)
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_cannot_read_other_users_application_404():
    headers_a, headers_b = make_user(), make_user()
    created = client.post(
        "/api/v1/applications", json=sample_application(), headers=headers_a
    ).json()
    r = client.get(f"/api/v1/applications/{created['id']}", headers=headers_b)
    assert r.status_code == 404  # NOT 403 — existence is not revealed


def test_cannot_update_other_users_application_404():
    headers_a, headers_b = make_user(), make_user()
    created = client.post(
        "/api/v1/applications", json=sample_application(), headers=headers_a
    ).json()
    r = client.patch(
        f"/api/v1/applications/{created['id']}", json={"status": "offer"}, headers=headers_b
    )
    assert r.status_code == 404


def test_cannot_delete_other_users_application_404():
    headers_a, headers_b = make_user(), make_user()
    created = client.post(
        "/api/v1/applications", json=sample_application(), headers=headers_a
    ).json()
    r = client.delete(f"/api/v1/applications/{created['id']}", headers=headers_b)
    assert r.status_code == 404


def test_status_update_works():
    headers = make_user()
    created = client.post(
        "/api/v1/applications", json=sample_application(), headers=headers
    ).json()
    r = client.patch(
        f"/api/v1/applications/{created['id']}", json={"status": "interview"}, headers=headers
    )
    assert r.status_code == 200
    assert r.json()["status"] == "interview"


def test_invalid_status_422():
    headers = make_user()
    created = client.post(
        "/api/v1/applications", json=sample_application(), headers=headers
    ).json()
    r = client.patch(
        f"/api/v1/applications/{created['id']}", json={"status": "banana"}, headers=headers
    )
    assert r.status_code == 422


def test_applications_require_auth_401():
    r = client.get("/api/v1/applications")
    assert r.status_code == 401