from pydantic import BaseModel, Field, model_validator
from typing import Optional
from datetime import datetime
from enum import Enum


class TipoPrerequisito(str, Enum):
    obligatorio = "obligatorio"
    recomendado = "recomendado"


# ─────────────────────────────────────────────
# REQUEST
# ─────────────────────────────────────────────

class PrerequistoCreate(BaseModel):
    asignatura_codigo:            str              = Field(..., example="BDT-301")
    asignatura_prerequisito_codigo: str            = Field(..., example="PRG-201")
    tipo:                         TipoPrerequisito = Field(..., example="obligatorio")

    @model_validator(mode="after")
    def codigos_distintos(self) -> "PrerequistoCreate":
        if self.asignatura_codigo == self.asignatura_prerequisito_codigo:
            raise ValueError(
                "asignatura_codigo y asignatura_prerequisito_codigo no pueden ser iguales"
            )
        return self


# ─────────────────────────────────────────────
# RESPONSE
# ─────────────────────────────────────────────

class PrerequistoResponse(BaseModel):
    id:                             int
    asignatura_id:                  int
    asignatura_prerequisito_id:     int
    asignatura_codigo:              str
    asignatura_prerequisito_codigo: str
    tipo:                           TipoPrerequisito
    created_at:                     datetime

    model_config = {"from_attributes": True}


class PrerequistoListResponse(BaseModel):
    asignatura_codigo: str
    tipo:              Optional[TipoPrerequisito] = None   # filtro aplicado
    total:             int
    items:             list[PrerequistoResponse]