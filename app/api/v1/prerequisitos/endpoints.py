import time
from typing import Optional
from fastapi import APIRouter, Depends, Header, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.dependencies import require_permission
from app.core.request_id import resolve_request_id
from app.core.responses import StandardResponse
from app.schemas.prerequisito import (
    PrerequistoCreate, PrerequistoResponse, PrerequistoListResponse,
)
from app.services.prerequisito_service import PrerequistoService
from app.services.auditoria_client import registrar_log

router = APIRouter(tags=["prerequisitos"])


# ── PRG-RF-016 — Asignar prerrequisito ──────────────────────────
@router.post(
    "/asignaturas/prerequisitos",
    response_model=StandardResponse[PrerequistoResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Asignar un prerrequisito a una asignatura",
)
async def asignar_prerequisito(
    body: PrerequistoCreate,
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_PREREQ_CREATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[PrerequistoResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = PrerequistoService(db)
    prereq = await service.asignar_prerequisito(body)

    # Enriquecer response con códigos
    from app.repositories.asignatura_repo import AsignaturaRepository
    asig_repo = AsignaturaRepository(db)
    asig = await asig_repo.get_by_id(prereq.asignatura_id)
    pre  = await asig_repo.get_by_id(prereq.asignatura_prerequisito_id)

    registrar_log(
        request_id=request_id,
        funcionalidad="asignar_prerequisito",
        metodo="POST",
        codigo_respuesta=201,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"{body.asignatura_codigo} requiere {body.asignatura_prerequisito_codigo}",
    )
    return StandardResponse.ok(
        data=PrerequistoResponse(
            id=prereq.id,
            asignatura_id=prereq.asignatura_id,
            asignatura_prerequisito_id=prereq.asignatura_prerequisito_id,
            asignatura_codigo=asig.codigo if asig else "",
            asignatura_prerequisito_codigo=pre.codigo if pre else "",
            tipo=prereq.tipo,
            created_at=prereq.created_at,
        ),
        message="Prerrequisito asignado exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-017 — Remover prerrequisito ──────────────────────────
@router.delete(
    "/asignaturas/{codigo}/prerequisitos/{prereq_codigo}",
    response_model=StandardResponse[None],
    status_code=status.HTTP_200_OK,
    summary="Remover un prerrequisito de una asignatura",
)
async def remover_prerequisito(
    codigo: str       = Path(..., description="Código de la asignatura"),
    prereq_codigo: str = Path(..., description="Código del prerrequisito a remover"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_PREREQ_DELETE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[None]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = PrerequistoService(db)
    await service.remover_prerequisito(codigo, prereq_codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="remover_prerequisito",
        metodo="DELETE",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Removido: {prereq_codigo} de {codigo}",
    )
    return StandardResponse.ok(
        data=None,
        message="Prerrequisito removido exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-018 — Consultar prerrequisitos ───────────────────────
@router.get(
    "/asignaturas/{codigo}/prerequisitos",
    response_model=StandardResponse[PrerequistoListResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar prerrequisitos de una asignatura",
)
async def consultar_prerequisitos(
    codigo: str = Path(..., description="Código de la asignatura"),
    tipo: Optional[str] = Query(None, description="obligatorio | recomendado"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_PREREQ_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[PrerequistoListResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = PrerequistoService(db)
    items, total = await service.consultar_prerequisitos(codigo, tipo)

    from app.repositories.asignatura_repo import AsignaturaRepository
    asig_repo = AsignaturaRepository(db)

    response_items = []
    for p in items:
        asig = await asig_repo.get_by_id(p.asignatura_id)
        pre  = await asig_repo.get_by_id(p.asignatura_prerequisito_id)
        response_items.append(PrerequistoResponse(
            id=p.id,
            asignatura_id=p.asignatura_id,
            asignatura_prerequisito_id=p.asignatura_prerequisito_id,
            asignatura_codigo=asig.codigo if asig else "",
            asignatura_prerequisito_codigo=pre.codigo if pre else "",
            tipo=p.tipo,
            created_at=p.created_at,
        ))

    registrar_log(
        request_id=request_id,
        funcionalidad="consultar_prerequisitos",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=PrerequistoListResponse(
            asignatura_codigo=codigo,
            tipo=tipo,
            total=total,
            items=response_items,
        ),
        message=f"{total} prerrequisito(s) encontrado(s)",
        request_id=request_id,
    )