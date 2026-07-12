"""Integration tests for the run management flow.

Exercises the workspace -> run -> logs cycle against a real SQLite database.
The background pipeline task is patched out so tests don't need PostgreSQL.
"""

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(autouse=True)
def _no_pipeline():
    """Prevent background pipeline tasks from starting during tests."""
    with patch("apollo_ai_api.routes.runs.start_pipeline"):
        yield


def test_run_lifecycle(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Full create workspace -> create run -> get run -> get logs cycle."""
    # Create workspace
    ws_resp = client.post(
        "/api/v1/workspaces",
        json={"name": "Run Test WS"},
        headers=auth_headers,
    )
    assert ws_resp.status_code == 201
    ws_id = ws_resp.json()["id"]

    # Create run
    run_resp = client.post(
        f"/api/v1/workspaces/{ws_id}/runs",
        json={"objective": "Build authentication"},
        headers=auth_headers,
    )
    assert run_resp.status_code == 201
    run = run_resp.json()
    run_id = run["id"]
    assert run["objective"] == "Build authentication"
    assert run["role"] == "pipeline"
    assert run["status"] == "queued"
    assert run["workspace_id"] == ws_id

    # List runs
    list_resp = client.get(f"/api/v1/workspaces/{ws_id}/runs", headers=auth_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1
    assert list_resp.json()[0]["id"] == run_id

    # Get run
    get_resp = client.get(f"/api/v1/runs/{run_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["objective"] == "Build authentication"

    # Get logs (empty because pipeline was patched)
    logs_resp = client.get(f"/api/v1/runs/{run_id}/logs", headers=auth_headers)
    assert logs_resp.status_code == 200
    assert logs_resp.json() == []


def test_run_rejects_unknown_workspace(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Creating a run under a non-existent workspace returns 404."""
    response = client.post(
        "/api/v1/workspaces/00000000-0000-0000-0000-000000000000/runs",
        json={"objective": "Nope"},
        headers=auth_headers,
    )
    assert response.status_code == 404


def test_get_unknown_run_returns_404(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Getting a non-existent run returns 404."""
    response = client.get(
        "/api/v1/runs/00000000-0000-0000-0000-000000000000",
        headers=auth_headers,
    )
    assert response.status_code == 404
