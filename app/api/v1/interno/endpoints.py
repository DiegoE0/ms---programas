import time
from fastapi import APIRouter, Depends, Header, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.dependencies import verify_s2s_token
from app.core.request_id import resolve_request_id
from app.core.responses import StandardResponse
from app.schemas.asignatura import AsignaturaResponse, AsignaturaListResponse
from app.schemas.interno import (
    ValidarPrerequisitosRequest,
    ValidarPrerequisitosResponse,
    PrerequisitoPendiente,
)
from app.services.asignatura_service import AsignaturaService
from app.services.prerequisito_service import PrerequistoService
from app.services.auditoria_client import registrar_log

router = APIRouter(prefix="/interno", tags=["interno"])


# ── PRG-RF-023 — Asignaturas activas para ms-horarios ───────────
@router.get(
    "/programas/{codigo}/asignaturas/activas",
    response_model=StandardResponse[AsignaturaListResponse],
    status_code=status.HTTP_200_OK,
    summary="[S2S] Asignaturas activas de un programa para ms-horarios",
)
async def asignaturas_para_horarios(
    codigo: str = Path(..., description="Código del programa"),
    x_app_token:  str = Header(..., alias="X-App-Token"),
    x_request_id: str = Header(..., alias="X-Request-ID"),
    _token: str = Depends(verify_s2s_token),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[AsignaturaListResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = AsignaturaService(db)
    items, total = await service.listar_activas_para_horarios(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="asignaturas_para_horarios",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        detalle=f"S2S HOR — programa: {codigo}",
    )
    return StandardResponse.ok(
        data=AsignaturaListResponse(
            total=total,
            programa=codigo,
            items=[AsignaturaResponse.model_validate(a) for a in items],
        ),
        message=f"{total} asignatura(s) activa(s)",
        request_id=request_id,
    )


# ── PRG-RF-024 — Validar prerrequisitos para ms-matriculas ──────
@router.post(
    "/asignaturas/validar-prerequisitos",
    response_model=StandardResponse[ValidarPrerequisitosResponse],
    status_code=status.HTTP_200_OK,
    summary="[S2S] Validar prerrequisitos de una asignatura para ms-matriculas",
)
async def validar_prerequisitos_para_matricula(
    body: ValidarPrerequisitosRequest,
    x_app_token:  str = Header(..., alias="X-App-Token"),
    x_request_id: str = Header(..., alias="X-Request-ID"),
    _token: str = Depends(verify_s2s_token),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ValidarPrerequisitosResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = PrerequistoService(db)
    cumple, pendientes = await service.validar_para_matricula(
        asignatura_codigo=body.asignatura_codigo,
        asignaturas_aprobadas=body.asignaturas_aprobadas,
    )
    registrar_log(
        request_id=request_id,
        funcionalidad="validar_prerequisitos_matricula",
        metodo="POST",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        detalle=f"S2S MAT — asignatura: {body.asignatura_codigo} cumple: {cumple}",
    )
    return StandardResponse.ok(
        data=ValidarPrerequisitosResponse(
            asignatura_codigo=body.asignatura_codigo,
            estudiante_id=body.estudiante_id,
            cumple=cumple,
            pendientes=[PrerequisitoPendiente(**p) for p in pendientes],
            message="Cumple todos los prerrequisitos" if cumple
                    else f"{len(pendientes)} prerrequisito(s) pendiente(s)",
        ),
        message="Validación completada",
        request_id=request_id,
    )