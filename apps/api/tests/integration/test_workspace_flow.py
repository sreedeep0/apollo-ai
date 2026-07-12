"""Integration tests for workspace CRUD against the database.

Exercises create, list, get, update, and delete operations with the user's
JWT, verifying that data persists correctly across requests.
"""

from fastapi.testclient import TestClient


def test_workspace_lifecycle(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Full create -> list -> get -> update -> delete cycle."""
    # Create
    create_resp = client.post(
        "/api/v1/workspaces",
        json={"name": "Integration Test WS"},
        headers=auth_headers,
    )
    assert create_resp.status_code == 201
    ws = create_resp.json()
    ws_id = ws["id"]
    assert ws["name"] == "Integration Test WS"
    assert "owner_id" in ws
    assert "created_at" in ws

    # List
    list_resp = client.get("/api/v1/workspaces", headers=auth_headers)
    assert list_resp.status_code == 200
    assert any(w["id"] == ws_id for w in list_resp.json())

    # Get
    get_resp = client.get(f"/api/v1/workspaces/{ws_id}", headers=auth_headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "Integration Test WS"

    # Update
    update_resp = client.put(
        f"/api/v1/workspaces/{ws_id}",
        json={"name": "Renamed WS"},
        headers=auth_headers,
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Renamed WS"

    # Verify update persisted
    get_resp = client.get(f"/api/v1/workspaces/{ws_id}", headers=auth_headers)
    assert get_resp.json()["name"] == "Renamed WS"

    # Delete
    delete_resp = client.delete(f"/api/v1/workspaces/{ws_id}", headers=auth_headers)
    assert delete_resp.status_code == 204

    # Verify deletion
    get_resp = client.get(f"/api/v1/workspaces/{ws_id}", headers=auth_headers)
    assert get_resp.status_code == 404


def test_workspace_isolation(client: TestClient, auth_headers: dict[str, str]) -> None:
    """Different users cannot see each other's workspaces."""
    # Create a workspace as test_user
    create_resp = client.post(
        "/api/v1/workspaces",
        json={"name": "Private WS"},
        headers=auth_headers,
    )
    assert create_resp.status_code == 201
    ws_id = create_resp.json()["id"]

    # A second user registers and tries to access it
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "other@example.com",
            "full_name": "Other User",
            "password": "Str0ng!Pass56",
        },
    )
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "other@example.com", "password": "Str0ng!Pass56"},
    )
    other_token = login_resp.json()["access_token"]
    other_headers = {"Authorization": f"Bearer {other_token}"}

    get_resp = client.get(f"/api/v1/workspaces/{ws_id}", headers=other_headers)
    assert get_resp.status_code == 403 or get_resp.status_code == 404
