import httpx
import psycopg
from fastapi.testclient import TestClient

from pqrs_local.main import app


def test_health_is_operational_and_does_not_expose_configuration(monkeypatch):
    def no_ollama(*_args, **_kwargs):
        raise httpx.ConnectError("unavailable")

    def no_postgres(*_args, **_kwargs):
        raise psycopg.OperationalError("unavailable")

    monkeypatch.setattr("pqrs_local.api.routes.httpx.get", no_ollama)
    monkeypatch.setattr("pqrs_local.api.routes.psycopg.connect", no_postgres)
    response = TestClient(app).get("/salud")

    assert response.status_code == 200
    result = response.json()
    assert set(result) == {"status", "components"}
    assert result["status"] in {"ok", "degraded"}
    assert all(
        state in {"ready", "unavailable", "not_configured"}
        for state in result["components"].values()
    )
    serialized = response.text.lower()
    assert "secret" not in serialized
    assert "credential" not in serialized
    assert "project_id" not in serialized
