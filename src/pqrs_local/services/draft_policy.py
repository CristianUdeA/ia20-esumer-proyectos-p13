"""Política de bloqueo y fundamento de borradores."""

from pqrs_local.domain.models import BorradorResponse, CitaFuente


def unfounded(reason: str = "No se encontró una fuente oficial aprobada") -> BorradorResponse:
    return BorradorResponse(
        texto_borrador=None,
        estado="sin fundamento",
        citas=[],
        revision_requerida=True,
        bloqueado_para_liberacion=True,
        motivo_revision=reason,
    )


def grounded(text: str, citations: list[CitaFuente]) -> BorradorResponse:
    if not citations or any(
        not citation.source_id.strip()
        or not citation.version.strip()
        or not citation.ubicacion.strip()
        or not citation.fragmento.strip()
        for citation in citations
    ):
        return unfounded()
    references = "\n".join(
        (
            f"- {citation.source_id} (versión {citation.version}), "
            f"{citation.ubicacion}: «{citation.fragmento}»"
        )
        for citation in citations
    )
    return BorradorResponse(
        texto_borrador=f"{text.strip()}\n\nFuentes verificables:\n{references}",
        estado="fundamentado",
        citas=citations,
        revision_requerida=True,
        bloqueado_para_liberacion=True,
        motivo_revision="Revisión humana requerida antes de cualquier liberación",
    )
