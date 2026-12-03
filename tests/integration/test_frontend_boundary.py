from pathlib import Path


def test_streamlit_frontend_only_uses_the_backend_http_client():
    frontend = Path("app/front/inicio.py").read_text(encoding="utf-8").lower()

    assert "httpx" in frontend
    assert "psycopg" not in frontend
    assert "ollama" not in frontend
    assert "pgvector" not in frontend

    client = Path("app/front/cliente_api.py").read_text(encoding="utf-8").lower()
    assert "httpx.request" in client
    assert "psycopg" not in client
    assert "ollama" not in client
