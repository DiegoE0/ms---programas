from pydantic import BaseModel, Field
from typing import Optional


# ─────────────────────────────────────────────
# PRG-RF-024 — Validar prerrequisitos (S2S)
# Consumidor: ms-matriculas [MAT]
# ─────────────────────────────────────────────

class ValidarPrerequisitosRequest(BaseModel):
    asignatura_codigo:      str       = Field(..., example="BDT-301")
    estudiante_id:          int       = Field(..., ge=1, example=101)
    asignaturas_aprobadas:  list[str] = Field(
        ...,
        description="Lista de códigos de asignaturas aprobadas por el estudiante",
        example=["MAT-101", "PRG-101", "PRG-201"],
    )


class PrerequisitoPendiente(BaseModel):
    codigo: str
    nombre: str
    tipo:   str   # obligatorio | recomendado


class ValidarPrerequisitosResponse(BaseModel):
    asignatura_codigo: str
    estudiante_id:     int
    cumple:            bool
    pendientes:        list[PrerequisitoPendiente]
    message:           str


# ─────────────────────────────────────────────
# PRG-RF-023 — Asignaturas activas (S2S)
# Consumidor: ms-horarios [HOR]
# Reutiliza AsignaturaListResponse de asignatura.py
# ─────────────────────────────────────────────