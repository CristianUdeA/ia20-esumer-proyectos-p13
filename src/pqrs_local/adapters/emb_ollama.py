"""Embeddings locales para documentos de conocimiento aprobados."""

import os
from urllib.parse import urlparse

import httpx


class EmbeddingUnavailableError(RuntimeError):
    """El proveedor local de embeddings no está disponible."""


def embed_controlled_query(text: str) -> list[float]:
    if text not in {
        "TEXTO_LIBRE_PQRS_NO_INTERPRETADO",
        "INSTRUCCION_DE_CLIENTE_DESCONFIADA",
        "MARCADOR_PRIVADO_ELIMINADO",
    }:
        raise ValueError("El texto de recuperación debe estar aislado y controlado")
    return _request_embedding(text)


def embed_approved_document(text: str, *, approved: bool) -> list[float]:
    if not approved or not text.strip():
        raise ValueError("Solo se admiten documentos aprobados y no vacíos")
    return _request_embedding(text)


def _request_embedding(text: str) -> list[float]:
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    if urlparse(base_url).hostname not in {"localhost", "127.0.0.1", "ollama"}:
        raise EmbeddingUnavailableError("El servicio de embeddings debe ser local")
    model = os.getenv("OLLAMA_EMBED_MODEL", "bge-m3")
    try:
        response = httpx.post(
            f"{base_url}/api/embed",
            json={"model": model, "input": text},
            timeout=45.0,
        )
        response.raise_for_status()
        vectors = response.json()["embeddings"]
        vector = vectors[0]
    except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
        raise EmbeddingUnavailableError("No fue posible calcular embedding local") from exc
    expected_dimension = int(os.getenv("RAG_EMBED_DIM", "1024"))
    if not isinstance(vector, list) or len(vector) != expected_dimension:
        raise EmbeddingUnavailableError("Dimensión de embedding inesperada")
    return vector
