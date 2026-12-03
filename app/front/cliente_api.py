"""Cliente HTTP para la única comunicación de Streamlit con el backend."""

import os
from urllib.parse import urlparse

import httpx


def api_request(method: str, path: str, **kwargs) -> httpx.Response:
    base_url = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")
    parsed = urlparse(base_url)
    if parsed.scheme != "http" or parsed.hostname not in {
        "localhost",
        "127.0.0.1",
        "fastapi",
    }:
        raise ValueError("API_URL debe apuntar al servicio local FastAPI")
    api_key = os.getenv("PQRS_API_KEY", "")
    headers = kwargs.pop("headers", {})
    if api_key:
        headers["X-API-Key"] = api_key
    return httpx.request(
        method,
        f"{base_url}{path}",
        headers=headers,
        timeout=httpx.Timeout(30.0, connect=3.0),
        **kwargs,
    )
