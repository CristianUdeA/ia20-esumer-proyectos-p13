"""Recuperación local restringida a fuentes aprobadas y vigentes."""

from pqrs_local.adapters.emb_ollama import (
    EmbeddingUnavailableError,
    embed_controlled_query,
)
from pqrs_local.adapters.pgvector_local import (
    VectorStoreUnavailableError,
    search_approved_chunks,
)
from pqrs_local.domain.models import CitaFuente
from app.servicios.rag import load_approved_sources


class RagUnavailableError(RuntimeError):
    """La recuperación local no pudo completarse."""


def retrieve_approved_sources(controlled_text: str) -> list[CitaFuente]:
    """No consulta ni vectoriza PQRS mientras no haya fuentes aprobadas."""
    try:
        sources = load_approved_sources()
    except ValueError as exc:
        raise RagUnavailableError("El manifiesto de fuentes no es válido") from exc
    if not sources:
        return []
    try:
        embedding = embed_controlled_query(controlled_text)
        allowed = [(source.source_id, source.version) for source in sources]
        return search_approved_chunks(embedding, approved_sources=allowed)
    except (EmbeddingUnavailableError, VectorStoreUnavailableError) as exc:
        raise RagUnavailableError("La recuperación local no está disponible") from exc
