from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from enum import Enum


class EstadoVersionMalla(str, Enum):
    vigente   = "vigente"
    historica = "historica"
    borrador  = "borrador"


# ─────────────────────────────────────────────
# REQUEST
# ─────────────────────────────────────────────

class VersionMallaCreate(BaseModel):
    version_id:            str           = Field(..., min_length=3, max_length=20, example="2026-v1")
    fecha_vigencia_inicio: date          = Field(..., example="2026-08-01")
    descripcion_cambios:   Optional[str] = Field(None, max_length=1000)


# ─────────────────────────────────────────────
# RESPONSE
# ─────────────────────────────────────────────

class VersionMallaResponse(BaseModel):
    id:                    int
    programa_id:           int
    version_id:            str
    fecha_vigencia_inicio: date
    fecha_vigencia_fin:    Optional[date]
    estado:                EstadoVersionMalla
    descripcion_cambios:   Optional[str]
    creado_por_usuario_id: int
    created_at:            datetime

    model_config = {"from_attributes": True}


class VersionMallaListResponse(BaseModel):
    programa_codigo: str
    total:           int
    items:           list[VersionMallaResponse]


# ─────────────────────────────────────────────
# MALLA COMPLETA (PRG-RF-019)
# ─────────────────────────────────────────────

class SemestreDetalle(BaseModel):
    semestre:         int
    creditos_minimos: Optional[int] = None
    creditos_maximos: Optional[int] = None
    asignaturas:      list

    model_config = {"from_attributes": True}


class MallaCurricularResponse(BaseModel):
    programa_codigo:  str
    programa_nombre:  str
    version_activa:   Optional[VersionMallaResponse]
    total_semestres:  int
    total_creditos:   int
    semestres:        list[SemestreDetalle]