"""Interfaz de extracción local respaldada por Ollama."""

from pqrs_local.adapters.ollama_local import (
    OllamaOutputError,
    OllamaUnavailableError,
    extract_fields,
)

__all__ = ["OllamaOutputError", "OllamaUnavailableError", "extract_fields"]
