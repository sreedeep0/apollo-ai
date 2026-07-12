"""Tests for authentication endpoints."""

from datetime import UTC, datetime
from unittest.mock import MagicMock
from uuid import uuid4

from fastapi.testclient import TestClient

from apollo_ai_api.models import User
from apollo_ai_api.security import hash_password

_STRONG_PASSWORD = "Str0ng!Pass12"
_WEAK_PASSWORD = "short"


def _make_user(email: str = "test@example.com", full_name: str = "Test User") -> User:
    """Helper to build a full User instance for mock returns."""
    return User(
        id=uuid4(),
        email=email,
        full_name=full_name,
        hashed_password=hash_password(_STRONG_PASSWORD),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


# ── Register ─────────────────────────────────────────────────────────────────


def test_register_creates_user(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.scalar.return_value = None  # no existing user

    # Simulate what ``db.commit()`` + ``db.refresh()`` do: assign id + timestamps.
    def _refresh(user_obj: User) -> None:
        if user_obj.id is None:
            user_obj.id = uuid4()
        if user_obj.created_at is None:
            user_obj.created_at = datetime.now(UTC)

    mock_db.refresh.side_effect = _refresh

    payload = {
        "email": "new@example.com",
        "full_name": "New User",
        "password": _STRONG_PASSWORD,
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert "access_token" in body
    assert body["user"]["email"] == "new@example.com"
    assert body["user"]["full_name"] == "New User"


def test_register_rejects_duplicate_email(client: TestClient, mock_db: MagicMock) -> None:
    existing = _make_user()
    mock_db.scalar.return_value = existing

    payload = {
        "email": "test@example.com",
        "full_name": "Duplicate",
        "password": _STRONG_PASSWORD,
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"].lower()


def test_register_rejects_weak_password(client: TestClient) -> None:
    payload = {
        "email": "weak@example.com",
        "full_name": "Weak Password",
        "password": _WEAK_PASSWORD,
    }

    response = client.post("/api/v1/auth/register", json=payload)

    assert response.status_code == 422


# ── Login ────────────────────────────────────────────────────────────────────


def test_login_succeeds(client: TestClient, mock_db: MagicMock) -> None:
    user = _make_user()
    mock_db.scalar.return_value = user

    payload = {"email": "test@example.com", "password": _STRONG_PASSWORD}

    response = client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 200
    body = response.json()
    assert "access_token" in body
    assert body["user"]["email"] == "test@example.com"


def test_login_fails_wrong_password(client: TestClient, mock_db: MagicMock) -> None:
    user = _make_user()
    mock_db.scalar.return_value = user

    payload = {"email": "test@example.com", "password": "WrongPass12345"}

    response = client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()


def test_login_fails_unknown_email(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.scalar.return_value = None

    payload = {"email": "nobody@example.com", "password": _STRONG_PASSWORD}

    response = client.post("/api/v1/auth/login", json=payload)

    assert response.status_code == 401


# ── Me ───────────────────────────────────────────────────────────────────────


def test_me_returns_current_user(client: TestClient) -> None:
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == "test@example.com"
    assert body["full_name"] == "Test User"


def test_me_rejects_unauthorized_when_not_overridden() -> None:
    """Test 401 responses with a client that does NOT override auth."""
    from unittest.mock import MagicMock

    from apollo_ai_api.db.session import get_db
    from apollo_ai_api.main import create_app

    app = create_app()
    app.dependency_overrides[get_db] = lambda: MagicMock()
    # Do NOT override get_current_user — let real JWT validation fail.

    with TestClient(app) as c:
        # No token at all
        resp = c.get("/api/v1/auth/me")
        assert resp.status_code == 401

        # Invalid token
        resp = c.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid.jwt.here"},
        )
        assert resp.status_code == 401
