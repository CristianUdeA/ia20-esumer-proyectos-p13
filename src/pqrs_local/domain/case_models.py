"""Contratos de casos locales, usados únicamente durante la sesión."""

from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from pqrs_local.domain.models import BorradorResponse, Clasificacion


class CasoCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    texto_pqrs: str = Field(min_length=1, max_length=50000)


class AprobacionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    aprobado_por: str = Field(min_length=1, max_length=160)
    texto_final: str = Field(min_length=1, max_length=50000)
    texto_final_hash: str = Field(pattern=r"^[a-fA-F0-9]{64}$")


class CasoSummary(BaseModel):
    radicado_id: UUID
    estado: Literal["revision", "clasificado", "borrador", "aprobado_localmente"]
    revision_requerida: bool
    tipo: str
    confianza: float = Field(ge=0, le=1)
    creado_en: str
    persistencia: Literal["volatil"] = "volatil"


class CasoDetail(CasoSummary):
    texto_pqrs: str
    clasificacion: Clasificacion
    borrador: BorradorResponse | None = None


class AprobacionResponse(BaseModel):
    radicado_id: UUID
    estado: Literal["aprobado_localmente"]
    aprobado_por: str
    texto_final_hash: str
    bloqueado_para_liberacion: Literal[True] = True
