"""Integration test fixtures — file-based SQLite database.

Overrides the parent ``tests/conftest.py`` fixtures with real-database-backed
versions so integration tests exercise the full ORM -> SQL -> response cycle.
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Generator
from pathlib import Path
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

# ── SQLite JSONB compat via compiler extension ───────────────────────────────
# This tells SQLAlchemy to handle ``postgresql.JSONB`` columns as standard
# ``JSON`` when the target dialect is SQLite.  No module-level patching needed.
from sqlalchemy.dialects.postgresql import JSONB  # noqa: E402
from sqlalchemy.ext.compiler import compiles  # noqa: E402
from sqlalchemy.orm import Session


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(element, compiler, **kw):
    return compiler.visit_JSON(element, **kw)


from apollo_ai_api.db.base import Base  # noqa: E402
from apollo_ai_api.db.session import get_db  # noqa: E402
from apollo_ai_api.main import create_app  # noqa: E402
from apollo_ai_api.models import User  # noqa: E402
from apollo_ai_api.security import create_access_token, hash_password  # noqa: E402

_TEST_USER_ID = UUID("00000000-0000-0000-0000-000000000001")


# ── Database lifecycle ───────────────────────────────────────────────────────


@pytest.fixture(scope="session")
def db_path() -> Generator[Path, None, None]:
    """Create a temporary file for the integration-test database."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        path = Path(f.name)
    yield path
    # Give SQLite a moment to release its lock before cleaning up.
    import gc

    gc.collect()
    try:
        os.unlink(path)
    except PermissionError:
        pass  # Windows file lock — cleanup is best-effort.


@pytest.fixture(scope="session")
def _engine(db_path: Path):
    """SQLAlchemy engine backed by *db_path*."""
    eng = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=eng)
    yield eng
    eng.dispose()


# ── Per-test session ─────────────────────────────────────────────────────────


@pytest.fixture
def db_session(_engine) -> Generator[Session, None, None]:
    """Provide a clean database session per test (rolled back on teardown)."""
    connection = _engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, autoflush=False, autocommit=False)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


# ── Auth helpers ─────────────────────────────────────────────────────────────


@pytest.fixture
def test_user(db_session: Session) -> User:
    """Create a user persisted in the integration-test database."""
    user = User(
        id=_TEST_USER_ID,
        email="test@example.com",
        full_name="Test User",
        hashed_password=hash_password("Str0ng!Pass12"),
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def auth_headers(test_user: User) -> dict[str, str]:
    """JWT authorization headers for *test_user*."""
    token = create_access_token(test_user.id)
    return {"Authorization": f"Bearer {token}"}


# ── Test client (overrides parent conftest) ──────────────────────────────────


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """Test client with ``get_db`` wired to the integration-test database.

    ``get_current_user`` is **not** overridden — tests pass real JWTs
    via ``auth_headers``.
    """
    app = create_app()

    def _override_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
