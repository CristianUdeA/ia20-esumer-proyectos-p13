"""Configuración exclusivamente local de PQRS."""

from dataclasses import dataclass
import os
from urllib.parse import urlparse


@dataclass(frozen=True)
class Settings:
    api_url: str
    ollama_base_url: str
    llm_model: str
    embedding_model: str
    embedding_dimension: int
    database_url: str
    max_text_length: int
    classification_confidence_threshold: float

    @classmethod
    def from_environment(cls) -> "Settings":
        """Lee configuración local y rechaza destinos fuera de Compose/local."""
        try:
            max_text_length = int(os.getenv("PQRS_MAX_TEXT_LENGTH", "50000"))
            confidence_threshold = float(
                os.getenv("PQRS_CLASSIFICATION_CONFIDENCE_THRESHOLD", "0.70")
            )
            embedding_dimension = int(os.getenv("RAG_EMBED_DIM", "1024"))
        except ValueError as exc:
            raise ValueError("Invalid local PQRS configuration") from exc

        if (
            max_text_length < 1
            or not 0 <= confidence_threshold <= 1
            or embedding_dimension < 1
        ):
            raise ValueError("Invalid local PQRS configuration")

        ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        parsed_ollama_url = urlparse(ollama_base_url)
        if parsed_ollama_url.scheme != "http" or parsed_ollama_url.hostname not in {
            "localhost",
            "127.0.0.1",
            "ollama",
        }:
            raise ValueError("OLLAMA_BASE_URL must point to a local service")

        database_url = os.getenv(
            "DATABASE_URL", "postgresql+psycopg://pqrs@localhost:5432/pqrs"
        )
        if urlparse(database_url).hostname not in {
            "localhost",
            "127.0.0.1",
            "postgres",
        }:
            raise ValueError("DATABASE_URL must point to a local database")

        api_url = os.getenv("API_URL", "http://127.0.0.1:8000")
        parsed_api_url = urlparse(api_url)
        if parsed_api_url.scheme != "http" or parsed_api_url.hostname not in {
            "localhost",
            "127.0.0.1",
            "fastapi",
        }:
            raise ValueError("API_URL must point to the local FastAPI service")

        return cls(
            api_url=api_url,
            ollama_base_url=ollama_base_url,
            llm_model=os.getenv("OLLAMA_LLM_MODEL", "qwen2.5:3b"),
            embedding_model=os.getenv("OLLAMA_EMBED_MODEL", "bge-m3"),
            embedding_dimension=embedding_dimension,
            database_url=database_url,
            max_text_length=max_text_length,
            classification_confidence_threshold=confidence_threshold,
        )
