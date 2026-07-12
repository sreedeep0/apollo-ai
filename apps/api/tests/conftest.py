"""Shared test fixtures and configuration.

Uses mocked database sessions so tests never need a real PostgreSQL or SQLite
database.  Pure unit tests (agents, security) don't use these fixtures.
"""

from __future__ import annotations

from collections.abc import Generator
from unittest.mock import MagicMock
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from apollo_ai_api.db.session import get_db
from apollo_ai_api.dependencies import get_current_user
from apollo_ai_api.main import create_app
from apollo_ai_api.models import User
from apollo_ai_api.security import create_access_token, hash_password

# Fixed UUID so workspace ownership checks are deterministic.
_TEST_USER_ID = UUID("00000000-0000-0000-0000-000000000001")
_SECOND_USER_ID = UUID("00000000-0000-0000-0000-000000000002")


# ── Mock DB helpers ──────────────────────────────────────────────────────────


@pytest.fixture
def mock_db() -> MagicMock:
    """A mock that stands in for a SQLAlchemy ``Session``.

    Test functions should configure return values on ``mock_db`` *before*
    making requests through the test client::

        mock_db.scalars.return_value.all.return_value = [workspace_1]
        mock_db.get.return_value = workspace_1
    """
    return MagicMock()


@pytest.fixture
def test_user() -> User:
    """Build a ``User`` instance (not persisted)."""
    return User(
        id=_TEST_USER_ID,
        email="test@example.com",
        full_name="Test User",
        hashed_password=hash_password("Str0ng!Pass12"),
    )


@pytest.fixture
def second_user() -> User:
    """A different user for permission-isolation tests."""
    return User(
        id=_SECOND_USER_ID,
        email="other@example.com",
        full_name="Other User",
        hashed_password=hash_password("Str0ng!Pass34"),
    )


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    """JWT authorization headers for *test_user*."""
    token = create_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def other_auth_headers(second_user: User) -> dict[str, str]:
    """JWT authorization headers for *second_user*."""
    token = create_access_token(second_user.id)
    return {"Authorization": f"Bearer {token}"}


# ── Test client ──────────────────────────────────────────────────────────────


@pytest.fixture
def client(
    mock_db: MagicMock,
    test_user: User,
) -> Generator[TestClient, None, None]:
    """Test client with ``get_db`` and ``get_current_user`` overridden.

    - ``get_db`` returns *mock_db* — test functions must wire its return
      values before exercising the API.
    - ``get_current_user`` returns *test_user* — all authenticated requests
      are automatically authorised.
    """
    app = create_app()

    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_current_user] = lambda: test_user

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
