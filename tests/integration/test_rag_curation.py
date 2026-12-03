import json
from datetime import date, timedelta

import pytest

from app.servicios.rag import (
    CurationError,
    SensitiveSourceError,
    ingest_approved_sources,
    load_approved_sources,
)
from app.adaptadores.db_vectores import ApprovedChunk, validate_chunk


def test_empty_manifest_is_valid_and_does_not_invent_sources(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"schema_version":"1.0","sources":[]}', encoding="utf-8")

    assert load_approved_sources(manifest) == []


def test_unapproved_sources_are_not_loaded(tmp_path):
    source_path = tmp_path / "policy.txt"
    source_path.write_text("Contenido sintético de prueba.", encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "sources": [
                    {
                        "source_id": "synthetic-pending",
                        "titulo": "Fuente sintética pendiente",
                        "tipo_fuente": "procedimiento",
                        "version": "0.1",
                        "ubicacion": "sección de prueba",
                        "revisor": "Pendiente",
                        "archivo": source_path.name,
                        "estado_aprobacion": "pendiente",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    assert load_approved_sources(manifest) == []


def test_approved_source_requires_a_verifiable_local_file_and_reviewer(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "sources": [
                    {
                        "source_id": "synthetic-approved",
                        "titulo": "Fuente de prueba",
                        "tipo_fuente": "procedimiento",
                        "version": "1",
                        "ubicacion": "página 1",
                        "revisor": "",
                        "archivo": "missing.txt",
                        "estado_aprobacion": "aprobada",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(CurationError):
        load_approved_sources(manifest)


def test_vector_chunk_rejects_unapproved_or_wrong_dimension_source():
    chunk = ApprovedChunk(
        source_id="pending",
        version="1",
        location="section 1",
        text="synthetic source fragment",
        embedding=[0.1, 0.2],
        approved=False,
        valid_until=None,
    )

    with pytest.raises(ValueError, match="aprobadas"):
        validate_chunk(chunk, dimension=2, today=date.today())


def test_expired_source_is_not_available_for_rag(tmp_path):
    source_path = tmp_path / "policy.txt"
    source_path.write_text("Contenido sintético.", encoding="utf-8")
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "sources": [
                    {
                        "source_id": "expired",
                        "titulo": "Fuente vencida",
                        "tipo_fuente": "procedimiento",
                        "version": "1",
                        "ubicacion": "página 1",
                        "revisor": "Revisor de prueba",
                        "archivo": source_path.name,
                        "estado_aprobacion": "aprobada",
                        "vigencia_hasta": (date.today() - timedelta(days=1)).isoformat(),
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    assert load_approved_sources(manifest) == []


def test_ingestion_stops_on_a_personal_data_canary_before_embedding(tmp_path):
    source_path = tmp_path / "policy.txt"
    source_path.write_text(
        "Fuente oficial sintética. Correo: example@example.test",
        encoding="utf-8",
    )
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "sources": [
                    {
                        "source_id": "canary",
                        "titulo": "Fuente sintética",
                        "tipo_fuente": "procedimiento",
                        "version": "1",
                        "ubicacion": "sección de prueba",
                        "revisor": "Revisor de prueba",
                        "archivo": source_path.name,
                        "estado_aprobacion": "aprobada",
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(SensitiveSourceError):
        ingest_approved_sources(manifest)
