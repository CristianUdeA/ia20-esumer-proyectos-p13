"""Servicio consultivo de borradores."""

from pqrs_local.adapters.ollama_local import (
    OllamaOutputError,
    OllamaUnavailableError,
    generate_grounded_draft,
)
from pqrs_local.domain.models import BorradorRequest, BorradorResponse
from pqrs_local.services.draft_policy import grounded, unfounded
from pqrs_local.services.input_safety import sanitize_for_controlled_context
from pqrs_local.services.rag import RagUnavailableError, retrieve_approved_sources


def prepare_draft(request: BorradorRequest) -> BorradorResponse:
    # Solo los metadatos controlados se usan para retrieval; el texto no se persiste.
    controlled_context = sanitize_for_controlled_context(request.texto_pqrs)
    try:
        citations = retrieve_approved_sources(controlled_context)
    except RagUnavailableError:
        return BorradorResponse(
            texto_borrador=None,
            estado="no_disponible",
            citas=[],
            revision_requerida=True,
            bloqueado_para_liberacion=True,
            motivo_revision="Fuente o generación no disponible",
        )

    if not citations:
        return unfounded()

    try:
        draft_text = generate_grounded_draft(request.texto_pqrs, citations)
    except (OllamaUnavailableError, OllamaOutputError):
        return BorradorResponse(
            texto_borrador=None,
            estado="no_disponible",
            citas=[],
            revision_requerida=True,
            bloqueado_para_liberacion=True,
            motivo_revision="El generador local no está disponible o devolvió una salida inválida",
        )
    return grounded(draft_text, citations)
