"""Emisión de eventos operativos limitados a metadatos permitidos."""

import json
import logging
from typing import Literal
from uuid import UUID


_LOGGER = logging.getLogger("pqrs.operaciones")
_RESULTS = {"ok", "degraded", "blocked", "error"}


def log_operational_event(
    *,
    correlation_id: UUID | str,
    route: str,
    result: Literal["ok", "degraded", "blocked", "error"],
    code: str,
    duration_ms: int,
    dependency_state: str,
) -> None:
    if result not in _RESULTS or duration_ms < 0:
        raise ValueError("Metadatos operativos inválidos")
    event = {
        "correlation_id": str(correlation_id),
        "ruta": route,
        "resultado": result,
        "codigo": code,
        "duracion_ms": duration_ms,
        "estado_dependencias": dependency_state,
    }
    _LOGGER.info("%s", json.dumps(event, ensure_ascii=True, separators=(",", ":")))
