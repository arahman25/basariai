"""Tests for Feature 001 health and readiness endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.config import _parse_origins
from app.main import app


def test_health_returns_ok_without_extra_fields() -> None:
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_ready_without_extra_fields() -> None:
    client = TestClient(app)
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_openapi_documents_health_and_readiness_routes() -> None:
    client = TestClient(app)
    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/health" in paths
    assert "/ready" in paths


def test_parse_origins_trims_whitespace_and_ignores_empty_entries() -> None:
    assert _parse_origins(" http://localhost:3000 , , https://example.com ") == (
        "http://localhost:3000",
        "https://example.com",
    )
    assert _parse_origins("") == ()
