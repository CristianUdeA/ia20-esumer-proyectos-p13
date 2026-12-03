"""Conexión PostgreSQL local sin persistencia de texto de PQRS."""

from urllib.parse import urlparse

import psycopg

from pqrs_local.config import Settings


def postgres_connection():
    """Abre una conexión; el consumidor es responsable de cerrarla."""
    settings = Settings.from_environment()
    database_url = settings.database_url.replace(
        "postgresql+psycopg://", "postgresql://", 1
    )
    host = urlparse(database_url).hostname
    if host not in {"localhost", "127.0.0.1", "postgres"}:
        raise ValueError("La base de datos debe ser local")
    return psycopg.connect(database_url, connect_timeout=2)
