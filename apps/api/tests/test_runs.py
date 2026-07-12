"""Tests for agent run management endpoints."""

from datetime import UTC, datetime
from unittest.mock import MagicMock, patch
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from apollo_ai_api.models import AgentRun, Workspace

_TEST_USER_ID = UUID("00000000-0000-0000-0000-000000000001")


# Patch start_pipeline in the runs module so background tasks don't fire.
@pytest.fixture(autouse=True)
def _no_pipeline():
    with patch("apollo_ai_api.routes.runs.start_pipeline"):
        yield


def _make_workspace() -> Workspace:
    return Workspace(
        id=uuid4(),
        name="Test WS",
        owner_id=_TEST_USER_ID,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


def _make_run(
    workspace_id: UUID,
    objective: str = "Test objective",
    status: str = "queued",
) -> AgentRun:
    return AgentRun(
        id=uuid4(),
        workspace_id=workspace_id,
        role="pipeline",
        objective=objective,
        status=status,
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )


# ── List runs ────────────────────────────────────────────────────────────────


def test_list_runs_empty(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace()
    mock_db.get.return_value = ws
    mock_db.scalars.return_value.all.return_value = []

    response = client.get(f"/api/v1/workspaces/{ws.id}/runs")

    assert response.status_code == 200
    assert response.json() == []


def test_list_runs_returns_runs(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace()
    run1 = _make_run(ws.id, "First run")
    run2 = _make_run(ws.id, "Second run")
    mock_db.get.return_value = ws
    mock_db.scalars.return_value.all.return_value = [run2, run1]

    response = client.get(f"/api/v1/workspaces/{ws.id}/runs")

    assert response.status_code == 200
    runs = response.json()
    assert len(runs) == 2
    assert runs[0]["objective"] == "Second run"
    assert runs[1]["objective"] == "First run"


def test_list_runs_returns_404_for_unknown_workspace(
    client: TestClient, mock_db: MagicMock,
) -> None:
    mock_db.get.return_value = None

    response = client.get(
        "/api/v1/workspaces/00000000-0000-0000-0000-000000000000/runs",
    )

    assert response.status_code == 404


# ── Create run ───────────────────────────────────────────────────────────────


def test_create_run_succeeds(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace()
    mock_db.get.return_value = ws

    def _refresh(obj: object) -> None:
        now = datetime.now(UTC)
        if hasattr(obj, "id") and obj.id is None:  # type: ignore[union-attr]
            obj.id = uuid4()  # type: ignore[union-attr]
        if hasattr(obj, "created_at") and obj.created_at is None:  # type: ignore[union-attr]
            obj.created_at = now  # type: ignore[union-attr]
        if hasattr(obj, "updated_at") and obj.updated_at is None:  # type: ignore[union-attr]
            obj.updated_at = now  # type: ignore[union-attr]

    mock_db.refresh.side_effect = _refresh

    response = client.post(
        f"/api/v1/workspaces/{ws.id}/runs",
        json={"objective": "Build auth"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["objective"] == "Build auth"
    assert body["role"] == "pipeline"
    assert body["status"] == "queued"
    assert "id" in body
    assert body["workspace_id"] == str(ws.id)


def test_create_run_returns_404_for_unknown_workspace(
    client: TestClient, mock_db: MagicMock,
) -> None:
    mock_db.get.return_value = None

    response = client.post(
        "/api/v1/workspaces/00000000-0000-0000-0000-000000000000/runs",
        json={"objective": "Nope"},
    )

    assert response.status_code == 404


def test_create_run_rejects_empty_objective(
    client: TestClient, mock_db: MagicMock,
) -> None:
    ws = _make_workspace()
    mock_db.get.return_value = ws

    response = client.post(
        f"/api/v1/workspaces/{ws.id}/runs",
        json={"objective": ""},
    )

    assert response.status_code == 422


# ── Get run ──────────────────────────────────────────────────────────────────


def test_get_run(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace()
    run = _make_run(ws.id)
    mock_db.get.side_effect = [run, ws]

    response = client.get(f"/api/v1/runs/{run.id}")

    assert response.status_code == 200
    assert response.json()["id"] == str(run.id)
    assert response.json()["workspace_id"] == str(ws.id)


def test_get_run_returns_404(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    response = client.get("/api/v1/runs/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404


# ── Get run logs ─────────────────────────────────────────────────────────────


def test_get_run_logs_empty(client: TestClient, mock_db: MagicMock) -> None:
    ws = _make_workspace()
    run = _make_run(ws.id)
    mock_db.get.side_effect = [run, ws]
    mock_db.scalars.return_value.all.return_value = []

    response = client.get(f"/api/v1/runs/{run.id}/logs")

    assert response.status_code == 200
    assert response.json() == []


def test_get_run_logs_returns_404(client: TestClient, mock_db: MagicMock) -> None:
    mock_db.get.return_value = None

    response = client.get(
        "/api/v1/runs/00000000-0000-0000-0000-000000000000/logs",
    )

    assert response.status_code == 404
