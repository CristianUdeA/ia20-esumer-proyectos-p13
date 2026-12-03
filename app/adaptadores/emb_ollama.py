"""Interfaz de embeddings locales con validación de curaduría."""

from pqrs_local.adapters.emb_ollama import (
    EmbeddingUnavailableError,
    embed_approved_document,
    embed_controlled_query,
)

__all__ = [
    "EmbeddingUnavailableError",
    "embed_approved_document",
    "embed_controlled_query",
]
