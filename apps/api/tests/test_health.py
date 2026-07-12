"""Tests for health-check and readiness endpoints."""

from unittest.mock import MagicMock

from fastapi.testclient import TestClient


def test_health_check_returns_ok(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "apollo-ai-api"}


def test_readiness_check_returns_ok(client: TestClient, mock_db: MagicMock) -> None:
    response = client.get("/api/v1/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready", "database": "ok"}
