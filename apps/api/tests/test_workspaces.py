"""Tests for workspace CRUD endpoints."""

from datetime import UTC, datetime
from unittest.mock import MagicMock
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from apollo_ai_api.models import Workspace


def _make_workspace(
    name: str = "My Project",
    owner_id: UUID | None = None,
) -> Workspace:
    return Workspace(
        id=uuid4(),
        name=name,
        owner_id=owner_id or uuid4(),
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


# ── List ─────────────────────────────────────────────────────────────────────


def test_list_workspaces_empty(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.scalars.return_value.all.return_value = []

    response = client.get("/api/v1/workspaces")

    assert response.status_code == 200
    assert response.json() == []


def test_list_workspaces_after_create(client: TestClient, mock_db: MagicMock) -> None:
    ws1 = _make_workspace("First")
    ws2 = _make_workspace("Second")
    mock_db.scalars.return_value.all.return_value = [ws1, ws2]

    response = client.get("/api/v1/workspaces")

    assert response.status_code == 200
    assert len(response.json()) == 2


# ── Create ───────────────────────────────────────────────────────────────────


def test_create_workspace(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.add.return_value = None
    mock_db.commit.return_value = None

    def _refresh(ws: object) -> None:
        if hasattr(ws, "id") and ws.id is None:  # type: ignore[union-attr]
            ws.id = uuid4()  # type: ignore[union-attr]
        if hasattr(ws, "created_at") and ws.created_at is None:  # type: ignore[union-attr]
            ws.created_at = datetime.now(UTC)
        if hasattr(ws, "updated_at") and ws.updated_at is None:  # type: ignore[union-attr]
            ws.updated_at = datetime.now(UTC)

    mock_db.refresh.side_effect = _refresh

    payload = {"name": "My Project"}

    response = client.post("/api/v1/workspaces", json=payload)

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "My Project"
    assert "id" in body
    assert "owner_id" in body
    assert "created_at" in body


def test_create_workspace_rejects_short_name(client: TestClient) -> None:
    payload = {"name": ""}

    response = client.post("/api/v1/workspaces", json=payload)

    assert response.status_code == 422


# ── Get ──────────────────────────────────────────────────────────────────────


def test_get_workspace(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace("My WS", owner_id=UUID("00000000-0000-0000-0000-000000000001"))
    mock_db.get.return_value = ws

    response = client.get(f"/api/v1/workspaces/{ws.id}")

    assert response.status_code == 200
    assert response.json()["name"] == "My WS"


def test_get_workspace_returns_404(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    response = client.get("/api/v1/workspaces/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


# ── Update ───────────────────────────────────────────────────────────────────


def test_update_workspace(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace("Original",
                         owner_id=UUID("00000000-0000-0000-0000-000000000001"))
    mock_db.get.return_value = ws

    response = client.put(
        f"/api/v1/workspaces/{ws.id}",
        json={"name": "Updated"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated"


def test_update_workspace_returns_404(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    response = client.put(
        "/api/v1/workspaces/00000000-0000-0000-0000-000000000000",
        json={"name": "Nope"},
    )

    assert response.status_code == 404


# ── Delete ───────────────────────────────────────────────────────────────────


def test_delete_workspace(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace("To Delete",
                         owner_id=UUID("00000000-0000-0000-0000-000000000001"))
    mock_db.get.return_value = ws

    response = client.delete(f"/api/v1/workspaces/{ws.id}")

    assert response.status_code == 204


def test_delete_workspace_returns_404(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    response = client.delete("/api/v1/workspaces/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


# ── Permission isolation ─────────────────────────────────────────────────────


def test_cannot_access_another_users_workspace(
    client: TestClient,
    mock_db: MagicMock,
) -> None:
    """Test_user (via get_current_user override) owns no workspace with this ID."""
    ws = _make_workspace(
        "Mine",
        owner_id=uuid4(),  # DIFFERENT from test_user's id (0000...)
    )
    mock_db.get.return_value = ws

    for method in ["GET", "PUT", "DELETE"]:
        if method == "PUT":
            resp = client.put(f"/api/v1/workspaces/{ws.id}", json={"name": "Hacked"})
        else:
            resp = client.request(method, f"/api/v1/workspaces/{ws.id}")
        assert resp.status_code == 403, f"{method} did not return 403"
