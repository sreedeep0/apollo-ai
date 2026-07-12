"""Integration tests for the full authentication flow.

Exercises the register -> login -> me cycle against a real SQLite database.
"""

from fastapi.testclient import TestClient

_STRONG_PASSWORD = "Str0ng!Pass12"


def test_register_and_login_flow(client: TestClient) -> None:
    """A new user can register, then log in with those credentials."""
    email = "newuser@example.com"

    # Register
    register_resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "New User", "password": _STRONG_PASSWORD},
    )
    assert register_resp.status_code == 201
    register_body = register_resp.json()
    assert register_body["user"]["email"] == email
    assert register_body["user"]["full_name"] == "New User"

    # Login
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": _STRONG_PASSWORD},
    )
    assert login_resp.status_code == 200
    login_body = login_resp.json()
    assert login_body["token_type"] == "bearer"
    assert login_body["user"]["email"] == email

    # Me (with token from login)
    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {login_body['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == email


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    """Registering an existing email returns 409."""
    email = "existing@example.com"

    # Create once
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "First", "password": _STRONG_PASSWORD},
    )

    # Duplicate
    resp = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Second", "password": _STRONG_PASSWORD},
    )
    assert resp.status_code == 409
    assert "already registered" in resp.json()["detail"].lower()


def test_login_fails_wrong_password(client: TestClient) -> None:
    """Logging in with wrong password returns 401."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "user@example.com",
            "full_name": "User",
            "password": _STRONG_PASSWORD,
        },
    )

    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "WrongPass12345"},
    )
    assert resp.status_code == 401
    assert "invalid" in resp.json()["detail"].lower()


def test_me_requires_auth(client: TestClient) -> None:
    """Accessing /me without a token returns 401."""
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401
