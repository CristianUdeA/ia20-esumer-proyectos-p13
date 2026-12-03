"""Consultas aisladas al índice local de fuentes aprobadas."""

import os
from urllib.parse import urlparse

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector

from pqrs_local.domain.models import CitaFuente


class VectorStoreUnavailableError(RuntimeError):
    """PostgreSQL/pgvector no permite recuperar fuentes aprobadas."""


def search_approved_chunks(
    embedding: list[float],
    approved_sources: list[tuple[str, str]],
    limit: int = 4,
) -> list[CitaFuente]:
    if not approved_sources:
        return []
    database_url = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://pqrs@localhost:5432/pqrs"
    ).replace("postgresql+psycopg://", "postgresql://", 1)
    if urlparse(database_url).hostname not in {"localhost", "127.0.0.1", "postgres"}:
        raise VectorStoreUnavailableError("La base vectorial debe ser local")

    query = """
        WITH manifest(source_id, version) AS (
            SELECT * FROM unnest(%s::text[], %s::text[])
        )
        SELECT f.source_id, f.version, c.ubicacion, c.texto_fragmento
        FROM rag.fragmentos AS c
        JOIN rag.fuentes_aprobadas AS f
          ON f.source_id = c.source_id AND f.version = c.version
        JOIN manifest AS m
          ON m.source_id = f.source_id AND m.version = f.version
        WHERE f.estado_aprobacion = 'aprobada'
          AND (f.vigencia_desde IS NULL OR f.vigencia_desde <= CURRENT_DATE)
          AND (f.vigencia_hasta IS NULL OR f.vigencia_hasta >= CURRENT_DATE)
        ORDER BY c.embedding <=> %s
        LIMIT %s
    """
    try:
        with psycopg.connect(database_url, connect_timeout=2) as connection:
            register_vector(connection)
            with connection.cursor() as cursor:
                cursor.execute(
                    query,
                    (
                        [source_id for source_id, _ in approved_sources],
                        [version for _, version in approved_sources],
                        Vector(embedding),
                        limit,
                    ),
                )
                rows = cursor.fetchall()
    except psycopg.Error as exc:
        raise VectorStoreUnavailableError(
            "No fue posible consultar el índice de fuentes"
        ) from exc

    return [
        CitaFuente(
            source_id=row[0],
            version=row[1],
            ubicacion=row[2],
            fragmento=row[3],
        )
        for row in rows
    ]
