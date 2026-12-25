"""Smoke tests for DocuFlow AI health endpoint."""

from fastapi.testclient import TestClient

from src.main import app


def test_health_endpoint() -> None:
    client = TestClient(app)
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["service"] == "DocuFlow AI"
    assert resp.json()["status"] in ("ok", "degraded")
