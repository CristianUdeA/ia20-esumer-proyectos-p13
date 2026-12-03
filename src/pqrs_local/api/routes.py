"""Rutas HTTP del servicio local."""

from datetime import datetime, timezone
import hashlib
import os
from typing import Literal
from uuid import UUID, uuid4
from urllib.parse import urlparse

import httpx
import psycopg
from fastapi import APIRouter, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pqrs_local.adapters.ollama_local import (
    OllamaOutputError,
    OllamaUnavailableError,
    extract_fields,
)
from pqrs_local.domain.case_models import (
    AprobacionRequest,
    AprobacionResponse,
    CasoCreateRequest,
    CasoDetail,
    CasoSummary,
)
from pqrs_local.domain.models import (
    BorradorRequest,
    BorradorResponse,
    ClasificarRequest,
    Clasificacion,
    MLClassificationResponse,
    SaludResponse,
)
from pqrs_local.services.approval import validate_release_approval
from pqrs_local.services.case_store import case_store
from pqrs_local.services.drafting import prepare_draft
from pqrs_local.services.input_safety import contains_instruction_attempt
from pqrs_local.services.ml_classifier import (
    ModelUnavailableError,
    classify_type,
    load_model,
)


router = APIRouter()


def _case_summary(record: dict) -> CasoSummary:
    return CasoSummary(
        radicado_id=record["radicado_id"],
        estado=record["estado"],
        revision_requerida=record["revision_requerida"],
        tipo=record["tipo"],
        confianza=record["confianza"],
        creado_en=record["creado_en"],
        persistencia="volatil",
    )


def _classify_with_extraction(text: str) -> Clasificacion:
    tipo, confidence, version = classify_type(text)
    fields: dict = {
        "cliente": None,
        "contrato": None,
        "tipo": tipo,
        "categoria": None,
        "urgencia": None,
        "resumen": None,
        "nivel_confianza": round(confidence, 4),
        "motivo": f"Clasificador local {version}.",
        "datos_ausentes": [],
        "revision_requerida": (
            confidence < 0.70 or contains_instruction_attempt(text)
        ),
    }
    try:
        fields.update(extract_fields(text))
    except (OllamaUnavailableError, OllamaOutputError):
        fields["revision_requerida"] = True
        fields["motivo"] = "Ollama no disponible o salida inválida."

    fields["datos_ausentes"] = [
        key for key in ("cliente", "contrato", "resumen") if not fields.get(key)
    ]
    fields["revision_requerida"] = (
        True
    )
    return Clasificacion(**fields)


@router.post("/clasificar", response_model=Clasificacion)
def clasificar(request: ClasificarRequest) -> Clasificacion:
    if not request.texto_pqrs.strip():
        raise HTTPException(
            status_code=422,
            detail={"code": "invalid_request", "review_required": True},
        )
    try:
        return _classify_with_extraction(request.texto_pqrs)
    except ModelUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "model_unavailable", "review_required": True},
        ) from exc


@router.post("/ml/clasificar", response_model=MLClassificationResponse)
def ml_clasificar(request: ClasificarRequest) -> MLClassificationResponse:
    if not request.texto_pqrs.strip():
        raise HTTPException(
            status_code=422,
            detail={
                "code": "invalid_request",
                "message": "El texto debe contener información para clasificar.",
                "review_required": True,
            },
        )
    try:
        tipo, confianza, version = classify_type(request.texto_pqrs)
    except ModelUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "model_unavailable", "review_required": True},
        ) from exc
    return MLClassificationResponse(
        tipo=tipo,
        confianza=round(confianza, 4),
        version_modelo=version,
        revision_requerida=(
            confianza < 0.70 or contains_instruction_attempt(request.texto_pqrs)
        ),
    )


@router.post("/borrador", response_model=BorradorResponse)
def borrador(request: BorradorRequest) -> BorradorResponse:
    return prepare_draft(request)


@router.get("/salud", response_model=SaludResponse)
def salud() -> SaludResponse:
    try:
        load_model()
        classifier_status = "ready"
    except ModelUnavailableError:
        classifier_status = "unavailable"

    ollama_status = "unavailable"
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    parsed_ollama = urlparse(base_url)
    if parsed_ollama.scheme == "http" and parsed_ollama.hostname in {
        "localhost",
        "127.0.0.1",
        "ollama",
    }:
        try:
            response = httpx.get(f"{base_url}/api/tags", timeout=0.5)
            if response.is_success:
                ollama_status = "ready"
        except httpx.HTTPError:
            pass

    postgres_status = "unavailable"
    pgvector_status = "unavailable"
    database_url = os.getenv(
        "DATABASE_URL", "postgresql+psycopg://pqrs@localhost:5432/pqrs"
    ).replace("postgresql+psycopg://", "postgresql://", 1)
    parsed_database = urlparse(database_url)
    if (
        parsed_database.scheme == "postgresql"
        and parsed_database.hostname in {"localhost", "127.0.0.1", "postgres"}
    ):
        try:
            with psycopg.connect(database_url, connect_timeout=1) as connection:
                with connection.cursor() as cursor:
                    cursor.execute(
                        "SELECT EXISTS (SELECT 1 FROM pg_extension WHERE extname = 'vector')"
                    )
                    has_pgvector = bool(cursor.fetchone()[0])
            postgres_status = "ready"
            pgvector_status = "ready" if has_pgvector else "unavailable"
        except (psycopg.Error, OSError, ValueError):
            pass

    components = {
        "fastapi": "ready",
        "clasificador": classifier_status,
        "ollama": ollama_status,
        "postgres": postgres_status,
        "pgvector": pgvector_status,
    }
    is_healthy = all(state == "ready" for state in components.values())
    return SaludResponse(
        status="ok" if is_healthy else "degraded",
        components=components,
    )


@router.post("/casos", response_model=CasoSummary, status_code=status.HTTP_201_CREATED)
def crear_caso(request: CasoCreateRequest) -> CasoSummary:
    if not request.texto_pqrs.strip():
        raise HTTPException(
            status_code=422,
            detail={"code": "invalid_request", "review_required": True},
        )
    created_at = datetime.now(timezone.utc).isoformat()
    radicado_id = uuid4()
    try:
        classification = _classify_with_extraction(request.texto_pqrs)
    except ModelUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "model_unavailable", "review_required": True},
        ) from exc
    record = {
        "radicado_id": radicado_id,
        "estado": "revision" if classification.revision_requerida else "clasificado",
        "revision_requerida": classification.revision_requerida,
        "tipo": classification.tipo,
        "confianza": classification.nivel_confianza,
        "creado_en": created_at,
        "persistencia": "volatil",
        "texto_pqrs": request.texto_pqrs,
        "clasificacion": classification,
        "borrador": None,
    }
    case_store.add(record)
    return _case_summary(record)


@router.get("/casos", response_model=list[CasoSummary])
def listar_casos(
    estado: Literal[
        "recibido",
        "clasificado",
        "revision",
        "borrador",
        "aprobado_localmente",
    ]
    | None = None,
) -> list[CasoSummary]:
    records = sorted(
        case_store.list(), key=lambda item: item["creado_en"], reverse=True
    )
    if estado is not None:
        records = [record for record in records if record["estado"] == estado]
    return [_case_summary(record) for record in records]


@router.get("/casos/{radicado_id}", response_model=CasoDetail)
def obtener_caso(radicado_id: UUID) -> CasoDetail:
    record = case_store.get(radicado_id)
    if record is None:
        raise HTTPException(status_code=404, detail={"code": "case_not_found"})
    return CasoDetail(**record)


@router.post(
    "/casos/{radicado_id}/borrador",
    response_model=BorradorResponse,
)
def crear_borrador(radicado_id: UUID) -> BorradorResponse:
    record = case_store.get(radicado_id)
    if record is None:
        raise HTTPException(status_code=404, detail={"code": "case_not_found"})
    draft = prepare_draft(BorradorRequest(texto_pqrs=record["texto_pqrs"]))
    record["borrador"] = draft
    if draft.estado == "fundamentado" and not draft.revision_requerida:
        record["estado"] = "borrador"
    else:
        record["estado"] = "revision"
        record["revision_requerida"] = True
    case_store.add(record)
    return draft


@router.post(
    "/casos/{radicado_id}/borrador/aprobar",
    response_model=AprobacionResponse,
)
def aprobar_borrador(
    radicado_id: UUID,
    request: AprobacionRequest,
) -> AprobacionResponse:
    record = case_store.get(radicado_id)
    if record is None:
        raise HTTPException(status_code=404, detail={"code": "case_not_found"})
    draft = record.get("borrador")
    if (
        draft is None
        or draft.estado != "fundamentado"
        or draft.revision_requerida
        or not draft.citas
    ):
        raise HTTPException(
            status_code=409,
            detail={"code": "approval_blocked", "review_required": True},
        )
    if not validate_release_approval(
        request.aprobado_por,
        request.texto_final_hash,
        request.texto_final,
    ):
        raise HTTPException(
            status_code=409,
            detail={"code": "approval_mismatch", "review_required": True},
        )
    record["estado"] = "aprobado_localmente"
    case_store.add(record)
    return AprobacionResponse(
        radicado_id=radicado_id,
        estado="aprobado_localmente",
        aprobado_por=request.aprobado_por.strip(),
        texto_final_hash=hashlib.sha256(
            request.texto_final.encode("utf-8")
        ).hexdigest(),
    )


async def safe_validation_error(
    _request: Request,
    _exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "code": "invalid_request",
            "message": "La solicitud no cumple el contrato; revise los campos sin incluir datos personales.",
            "review_required": True,
        },
    )


async def safe_http_error(
    _request: Request,
    exc: HTTPException,
) -> JSONResponse:
    detail = exc.detail
    content = {
        "code": detail.get("code", "request_failed")
        if isinstance(detail, dict)
        else "request_failed",
        "message": detail.get("message", "La operación no pudo completarse.")
        if isinstance(detail, dict)
        else "La operación no pudo completarse.",
        "review_required": detail.get("review_required", True)
        if isinstance(detail, dict)
        else True,
    }
    return JSONResponse(status_code=exc.status_code, content=content)
