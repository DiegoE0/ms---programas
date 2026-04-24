import time
from typing import Optional
from fastapi import APIRouter, Depends, Header, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.dependencies import require_permission
from app.core.request_id import resolve_request_id
from app.core.responses import StandardResponse
from app.schemas.asignatura import (
    AsignaturaCreate, AsignaturaUpdate,
    AsignaturaResponse, AsignaturaListResponse,
)
from app.services.asignatura_service import AsignaturaService
from app.services.auditoria_client import registrar_log

router = APIRouter(tags=["asignaturas"])


# ── PRG-RF-012 — Crear asignatura ───────────────────────────────
@router.post(
    "/asignaturas",
    response_model=StandardResponse[AsignaturaResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Crear una nueva asignatura",
)
async def crear_asignatura(
    body: AsignaturaCreate,
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_SUBJECT_CREATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[AsignaturaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = AsignaturaService(db)
    asignatura = await service.crear_asignatura(body)
    registrar_log(
        request_id=request_id,
        funcionalidad="crear_asignatura",
        metodo="POST",
        codigo_respuesta=201,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Asignatura creada: {asignatura.codigo}",
    )
    return StandardResponse.ok(
        data=AsignaturaResponse.model_validate(asignatura),
        message="Asignatura creada exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-013 — Consultar asignatura ──────────────────────────
@router.get(
    "/asignaturas/{codigo}",
    response_model=StandardResponse[AsignaturaResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar una asignatura por código",
)
async def consultar_asignatura(
    codigo: str = Path(..., description="Código de la asignatura"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_SUBJECT_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[AsignaturaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = AsignaturaService(db)
    asignatura = await service.consultar_asignatura(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="consultar_asignatura",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=AsignaturaResponse.model_validate(asignatura),
        message="Asignatura encontrada",
        request_id=request_id,
    )


# ── PRG-RF-014 — Listar asignaturas de un programa ─────────────
@router.get(
    "/programas/{codigo}/asignaturas",
    response_model=StandardResponse[AsignaturaListResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar asignaturas de un programa",
)
async def listar_asignaturas(
    codigo: str = Path(..., description="Código del programa"),
    semestre: Optional[int] = Query(None, ge=1, le=20),
    estado:   Optional[str] = Query(None),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_SUBJECT_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[AsignaturaListResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = AsignaturaService(db)
    items, total = await service.listar_asignaturas(codigo, semestre, estado)
    registrar_log(
        request_id=request_id,
        funcionalidad="listar_asignaturas",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=AsignaturaListResponse(
            total=total,
            programa=codigo,
            items=[AsignaturaResponse.model_validate(a) for a in items],
        ),
        message=f"{total} asignatura(s) encontrada(s)",
        request_id=request_id,
    )


# ── PRG-RF-015 — Actualizar asignatura ─────────────────────────
@router.patch(
    "/asignaturas/{codigo}",
    response_model=StandardResponse[AsignaturaResponse],
    status_code=status.HTTP_200_OK,
    summary="Actualizar datos de una asignatura",
)
async def actualizar_asignatura(
    body: AsignaturaUpdate,
    codigo: str = Path(..., description="Código de la asignatura"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_SUBJECT_UPDATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[AsignaturaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = AsignaturaService(db)
    asignatura = await service.actualizar_asignatura(codigo, body)
    registrar_log(
        request_id=request_id,
        funcionalidad="actualizar_asignatura",
        metodo="PATCH",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Asignatura actualizada: {codigo}",
    )
    return StandardResponse.ok(
        data=AsignaturaResponse.model_validate(asignatura),
        message="Asignatura actualizada exitosamente",
        request_id=request_id,
    )