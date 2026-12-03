"""Acceso pgvector para fuentes aprobadas, nunca para casos."""

from dataclasses import dataclass
from datetime import date
import os
from urllib.parse import urlparse
from uuid import uuid4

import psycopg
from pgvector import Vector
from pgvector.psycopg import register_vector


@dataclass(frozen=True)
class ApprovedChunk:
    source_id: str
    version: str
    location: str
    text: str
    embedding: list[float]
    approved: bool
    valid_until: date | None


def validate_chunk(chunk: ApprovedChunk, dimension: int, today: date) -> None:
    if not chunk.approved:
        raise ValueError("Solo se admiten fuentes aprobadas")
    if chunk.valid_until is not None and chunk.valid_until < today:
        raise ValueError("La fuente está vencida")
    if not chunk.source_id or not chunk.version or not chunk.location or not chunk.text:
        raise ValueError("La fuente no tiene metadatos verificables")
    if len(chunk.embedding) != dimension:
        raise ValueError("La dimensión del embedding no coincide con pgvector")


def as_pgvector(embedding: list[float]) -> Vector:
    return Vector(embedding)


def persist_approved_source(source: object, chunks: list[ApprovedChunk]) -> int:
    database_url = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://pqrs@localhost:5432/pqrs"
    ).replace("postgresql+psycopg://", "postgresql://", 1)
    if urlparse(database_url).hostname not in {"localhost", "127.0.0.1", "postgres"}:
        raise ValueError("La base vectorial debe ser local")

    with psycopg.connect(database_url, connect_timeout=2) as connection:
        register_vector(connection)
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO rag.fuentes_aprobadas
                    (source_id, version, titulo, tipo_fuente, ubicacion, revisor,
                     estado_aprobacion, vigencia_desde, vigencia_hasta)
                VALUES (%s, %s, %s, %s, %s, %s, 'aprobada', %s, %s)
                ON CONFLICT (source_id, version) DO UPDATE SET
                    titulo = EXCLUDED.titulo,
                    tipo_fuente = EXCLUDED.tipo_fuente,
                    ubicacion = EXCLUDED.ubicacion,
                    revisor = EXCLUDED.revisor,
                    estado_aprobacion = 'aprobada',
                    vigencia_desde = EXCLUDED.vigencia_desde,
                    vigencia_hasta = EXCLUDED.vigencia_hasta
                """,
                (
                    source.source_id,
                    source.version,
                    source.title,
                    source.source_type,
                    source.location,
                    source.approved_by,
                    source.valid_from,
                    source.valid_until,
                ),
            )
            cursor.execute(
                "DELETE FROM rag.fragmentos WHERE source_id = %s AND version = %s",
                (source.source_id, source.version),
            )
            for chunk in chunks:
                validate_chunk(chunk, dimension=1024, today=date.today())
                cursor.execute(
                    """
                    INSERT INTO rag.fragmentos
                        (chunk_id, source_id, version, ubicacion,
                         texto_fragmento, embedding_model, embedding)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        uuid4(),
                        chunk.source_id,
                        chunk.version,
                        chunk.location,
                        chunk.text,
                        os.getenv("OLLAMA_EMBED_MODEL", "bge-m3"),
                        Vector(chunk.embedding),
                    ),
                )
    return len(chunks)
