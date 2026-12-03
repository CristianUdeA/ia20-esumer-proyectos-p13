import hashlib

from fastapi.testclient import TestClient
import httpx
import psycopg

from pqrs_local.main import app


client = TestClient(app)


def ollama_unavailable(_text):
    from pqrs_local.adapters.ollama_local import OllamaUnavailableError

    raise OllamaUnavailableError("not available in test")


def test_case_can_be_created_and_listed_without_durable_storage(monkeypatch):
    monkeypatch.setattr("pqrs_local.api.routes.extract_fields", ollama_unavailable)
    response = client.post(
        "/casos",
        json={"texto_pqrs": "Solicito una copia de mi factura."},
    )

    assert response.status_code == 201
    created = response.json()
    assert created["radicado_id"]
    assert created["estado"] in {"revision", "clasificado"}
    assert created["persistencia"] == "volatil"

    listed = client.get("/casos")
    assert listed.status_code == 200
    assert any(item["radicado_id"] == created["radicado_id"] for item in listed.json())
    filtered = client.get("/casos", params={"estado": created["estado"]})
    assert filtered.status_code == 200
    assert any(item["radicado_id"] == created["radicado_id"] for item in filtered.json())
    invalid_filter = client.get("/casos", params={"estado": "enviado"})
    assert invalid_filter.status_code == 422
    assert "enviado" not in invalid_filter.text

    detail = client.get(f"/casos/{created['radicado_id']}")
    assert detail.status_code == 200
    assert detail.json()["radicado_id"] == created["radicado_id"]


def test_case_approval_and_release_remain_blocked_without_verified_sources(monkeypatch):
    monkeypatch.setattr("pqrs_local.api.routes.extract_fields", ollama_unavailable)
    created = client.post(
        "/casos",
        json={"texto_pqrs": "Solicito revisar un cobro duplicado."},
    ).json()

    response = client.post(
        f"/casos/{created['radicado_id']}/borrador/aprobar",
        json={
            "aprobado_por": "Revisor local",
            "texto_final": "Respuesta de prueba",
            "texto_final_hash": hashlib.sha256(
                b"Respuesta de prueba"
            ).hexdigest(),
        },
    )
    assert response.status_code == 409
    assert response.json()["code"] == "approval_blocked"
    assert "/enviar" not in app.openapi()["paths"]


def test_health_reports_local_dependency_states_without_secrets(monkeypatch):
    def no_ollama(*_args, **_kwargs):
        raise httpx.ConnectError("unavailable")

    def no_postgres(*_args, **_kwargs):
        raise psycopg.OperationalError("unavailable")

    monkeypatch.setattr("pqrs_local.api.routes.httpx.get", no_ollama)
    monkeypatch.setattr("pqrs_local.api.routes.psycopg.connect", no_postgres)
    response = client.get("/salud")

    assert response.status_code == 200
    result = response.json()
    assert {"fastapi", "ollama", "postgres", "pgvector"} <= set(
        result["components"]
    )
    assert "secret" not in response.text.lower()


def test_openapi_exposes_local_workflow_without_release_operations():
    paths = app.openapi()["paths"]

    assert "/ml/clasificar" in paths
    assert "/casos" in paths
    assert "/casos/{radicado_id}/borrador/aprobar" in paths
    assert "/enviar" not in paths
    assert "/entregar" not in paths


def test_http_errors_use_safe_consistent_shape_without_echoing_case_text():
    response = client.get("/casos/00000000-0000-0000-0000-000000000000")

    assert response.status_code == 404
    assert response.json()["code"] == "case_not_found"
    assert response.json()["message"]
    assert response.json()["review_required"] is True


def test_optional_api_key_blocks_requests_without_logging_case_content(monkeypatch):
    monkeypatch.setenv("PQRS_API_KEY", "synthetic-test-key")
    response = client.get("/casos")

    assert response.status_code == 401
    assert response.json()["code"] == "unauthorized"
    assert "synthetic-test-key" not in response.text
