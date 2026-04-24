from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class TipoAsignatura(str, Enum):
    teorica          = "teorica"
    practica         = "practica"
    teorico_practica = "teorico_practica"


class EstadoAsignatura(str, Enum):
    activo   = "activo"
    inactivo = "inactivo"


# ─────────────────────────────────────────────
# REQUEST
# ─────────────────────────────────────────────

class AsignaturaCreate(BaseModel):
    codigo:            str            = Field(..., min_length=2, max_length=20,  example="MAT-101")
    nombre:            str            = Field(..., min_length=3, max_length=150, example="Cálculo Diferencial")
    descripcion:       str            = Field(..., max_length=500)
    creditos:          int            = Field(..., ge=1, le=20,  example=3)
    semestre_sugerido: int            = Field(..., ge=1, le=20,  example=1)
    programa_codigo:   str            = Field(...,               example="ING-SIS")
    horas_semanales:   int            = Field(..., ge=1, le=40,  example=4)
    tipo:              TipoAsignatura = Field(...,               example="teorica")
    estado:            EstadoAsignatura = Field(EstadoAsignatura.activo)


class AsignaturaUpdate(BaseModel):
    nombre:            Optional[str]              = Field(None, min_length=3, max_length=150)
    descripcion:       Optional[str]              = Field(None, max_length=500)
    creditos:          Optional[int]              = Field(None, ge=1, le=20)
    semestre_sugerido: Optional[int]              = Field(None, ge=1, le=20)
    horas_semanales:   Optional[int]              = Field(None, ge=1, le=40)
    tipo:              Optional[TipoAsignatura]   = None
    estado:            Optional[EstadoAsignatura] = None


# ─────────────────────────────────────────────
# RESPONSE
# ─────────────────────────────────────────────

class AsignaturaResponse(BaseModel):
    id:                int
    codigo:            str
    nombre:            str
    descripcion:       Optional[str]
    creditos:          int
    semestre_sugerido: int
    programa_id:       int
    horas_semanales:   int
    tipo:              TipoAsignatura
    estado:            EstadoAsignatura
    created_at:        datetime
    updated_at:        datetime

    model_config = {"from_attributes": True}


class AsignaturaListResponse(BaseModel):
    total:    int
    programa: Optional[str] = None   # código del programa filtrado
    items:    list[AsignaturaResponse]