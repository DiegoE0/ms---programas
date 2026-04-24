from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class EstadoPrograma(str, Enum):
    activo      = "activo"
    inactivo    = "inactivo"
    en_revision = "en_revision"


# ─────────────────────────────────────────────
# REQUEST
# ─────────────────────────────────────────────

class ProgramaCreate(BaseModel):
    codigo:             str           = Field(..., min_length=2, max_length=20,  example="ING-SIS")
    nombre:             str           = Field(..., min_length=3, max_length=150, example="Ingeniería de Sistemas")
    descripcion:        str           = Field(..., max_length=500)
    duracion_semestres: int           = Field(..., ge=1, le=20,  example=10)
    total_creditos:     int           = Field(..., ge=1,         example=160)
    estado:             EstadoPrograma = Field(...,              example="activo")
    coordinador_id:     int           = Field(..., ge=1,         example=42)


class ProgramaUpdate(BaseModel):
    nombre:             Optional[str]             = Field(None, min_length=3, max_length=150)
    descripcion:        Optional[str]             = Field(None, max_length=500)
    duracion_semestres: Optional[int]             = Field(None, ge=1, le=20)
    total_creditos:     Optional[int]             = Field(None, ge=1)
    estado:             Optional[EstadoPrograma]  = None
    coordinador_id:     Optional[int]             = Field(None, ge=1)


# ─────────────────────────────────────────────
# RESPONSE
# ─────────────────────────────────────────────

class ProgramaResponse(BaseModel):
    id:                 int
    codigo:             str
    nombre:             str
    descripcion:        Optional[str]
    duracion_semestres: int
    total_creditos:     int
    estado:             EstadoPrograma
    coordinador_id:     Optional[int]
    created_at:         datetime
    updated_at:         datetime

    model_config = {"from_attributes": True}


class ProgramaListResponse(BaseModel):
    total: int
    skip:  int
    limit: int
    items: list[ProgramaResponse]