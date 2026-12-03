"""Modelos de dominio compartidos por FastAPI y sus servicios."""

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
    CitaFuente,
    Clasificacion,
    ClasificarRequest,
    SaludResponse,
)

__all__ = [
    "AprobacionRequest",
    "AprobacionResponse",
    "BorradorRequest",
    "BorradorResponse",
    "CasoCreateRequest",
    "CasoDetail",
    "CasoSummary",
    "CitaFuente",
    "Clasificacion",
    "ClasificarRequest",
    "SaludResponse",
]
