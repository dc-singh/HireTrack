import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def fresh_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def test_register_returns_201_and_no_hash():
    r = client.post(
        "/api/v1/auth/register",
        json={"email": fresh_email(), "password": "secret-pass-1", "full_name": "Test User"},
    )
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert "hashed_password" not in body  # the leak test — contract must not expose storage


def test_register_duplicate_email_409():
    email = fresh_email()
    payload = {"email": email, "password": "secret-pass-1", "full_name": "Test User"}
    assert client.post("/api/v1/auth/register", json=payload).status_code == 201
    assert client.post("/api/v1/auth/register", json=payload).status_code == 409


def test_register_invalid_email_422():
    r = client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "secret-pass-1", "full_name": "Test User"},
    )
    assert r.status_code == 422


def test_login_returns_token():
    email, pw = fresh_email(), "secret-pass-1"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": pw, "full_name": "Test User"},
    )
    r = client.post("/api/v1/auth/login", data={"username": email, "password": pw})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password_401():
    email, pw = fresh_email(), "secret-pass-1"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": pw, "full_name": "Test User"},
    )
    r = client.post("/api/v1/auth/login", data={"username": email, "password": "wrong-pass"})
    assert r.status_code == 401


def test_me_without_token_401():
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401


def test_me_returns_current_user():
    email, pw = fresh_email(), "secret-pass-1"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": pw, "full_name": "Test User"},
    )
    token = client.post("/api/v1/auth/login", data={"username": email, "password": pw}).json()[
        "access_token"
    ]
    r = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == email