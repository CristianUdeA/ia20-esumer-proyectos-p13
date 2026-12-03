"""Validación de manifiesto para la base de conocimiento local."""

from dataclasses import dataclass
from datetime import date
import json
from pathlib import Path
import re

from app.adaptadores.db_vectores import ApprovedChunk, persist_approved_source
from app.adaptadores.emb_ollama import embed_approved_document


KNOWLEDGE_DIR = Path(__file__).resolve().parents[2] / "insumos" / "base_conocimiento"


@dataclass(frozen=True)
class KnowledgeSource:
    source_id: str
    title: str
    source_type: str
    version: str
    location: str
    approved_by: str
    content_path: Path
    valid_from: date | None
    valid_until: date | None


class CurationError(ValueError):
    """La fuente no satisface los requisitos de curaduría."""


class SensitiveSourceError(CurationError):
    """Se detectó contenido con apariencia de datos personales."""


def load_approved_sources(
    manifest_path: Path = KNOWLEDGE_DIR / "manifest.json",
    today: date | None = None,
) -> list[KnowledgeSource]:
    current_date = today or date.today()
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise CurationError("No se pudo leer el manifiesto de conocimiento") from exc
    if not isinstance(manifest, dict) or not isinstance(manifest.get("sources"), list):
        raise CurationError("El manifiesto no cumple el esquema esperado")

    root = manifest_path.parent.resolve()
    approved = []
    for raw in manifest["sources"]:
        if not isinstance(raw, dict):
            raise CurationError("Registro de fuente inválido")
        if raw.get("estado_aprobacion") != "aprobada":
            continue
        required = (
            "source_id",
            "titulo",
            "tipo_fuente",
            "version",
            "ubicacion",
            "revisor",
            "archivo",
        )
        if any(not isinstance(raw.get(field), str) or not raw[field].strip() for field in required):
            raise CurationError("La fuente aprobada no tiene metadatos completos")
        source_path = (root / raw["archivo"]).resolve()
        if root not in source_path.parents or not source_path.is_file():
            raise CurationError("La ubicación de la fuente no es válida")
        valid_from = None
        if raw.get("vigencia_desde"):
            try:
                valid_from = date.fromisoformat(raw["vigencia_desde"])
            except (TypeError, ValueError) as exc:
                raise CurationError("Fecha de vigencia inválida") from exc
            if valid_from > current_date:
                continue
        valid_until = None
        if raw.get("vigencia_hasta"):
            try:
                valid_until = date.fromisoformat(raw["vigencia_hasta"])
            except (TypeError, ValueError) as exc:
                raise CurationError("Fecha de vigencia inválida") from exc
            if valid_until < current_date:
                continue
        approved.append(
            KnowledgeSource(
                source_id=raw["source_id"],
                title=raw["titulo"],
                source_type=raw["tipo_fuente"],
                version=raw["version"],
                location=raw["ubicacion"],
                approved_by=raw["revisor"],
                content_path=source_path,
                valid_from=valid_from,
                valid_until=valid_until,
            )
        )
    return approved


def ingest_approved_sources(
    manifest_path: Path = KNOWLEDGE_DIR / "manifest.json",
) -> dict[str, int]:
    sources = load_approved_sources(manifest_path)
    ingested: dict[str, int] = {}
    for source in sources:
        content = source.content_path.read_text(encoding="utf-8")
        if not content.strip():
            raise CurationError("La fuente aprobada está vacía")
        if _contains_personal_data(content):
            raise SensitiveSourceError("La fuente contiene un patrón de dato personal")
        chunks = [
            content[index : index + 1200].strip()
            for index in range(0, len(content), 1200)
        ]
        chunks = [chunk for chunk in chunks if chunk]
        vector_chunks = [
            ApprovedChunk(
                source_id=source.source_id,
                version=source.version,
                location=f"{source.location} · fragmento {index + 1}",
                text=chunk,
                embedding=embed_approved_document(chunk, approved=True),
                approved=True,
                valid_until=source.valid_until,
            )
            for index, chunk in enumerate(chunks)
        ]
        ingested[source.source_id] = persist_approved_source(source, vector_chunks)
    return ingested


def _contains_personal_data(text: str) -> bool:
    patterns = (
        r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",
        r"\b(?:\+?57\s*)?(?:3\d{2})[\s-]?\d{3}[\s-]?\d{4}\b",
        r"\b(?:CC|cédula|cedula)\s*(?:N[úu]m(?:ero)?\.?\s*)?\d{6,12}\b",
        r"\bMARCADOR_(?:PII|PRIVADO|SINTETICO)[A-Z0-9_]*\b",
    )
    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)
