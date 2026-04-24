import time
from typing import Optional
from fastapi import APIRouter, Depends, Header, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.dependencies import require_permission
from app.core.request_id import resolve_request_id
from app.core.responses import StandardResponse
from app.schemas.programa import (
    ProgramaCreate, ProgramaUpdate,
    ProgramaResponse, ProgramaListResponse,
)
from app.services.programa_service import ProgramaService
from app.services.auditoria_client import registrar_log

router = APIRouter(prefix="/programas", tags=["programas"])


# ── PRG-RF-007 — Crear programa ─────────────────────────────────
@router.post(
    "",
    response_model=StandardResponse[ProgramaResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Crear un nuevo programa académico",
)
async def crear_programa(
    body: ProgramaCreate,
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_CREATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ProgramaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = ProgramaService(db)
    programa = await service.crear_programa(body, request_id)
    registrar_log(
        request_id=request_id,
        funcionalidad="crear_programa",
        metodo="POST",
        codigo_respuesta=201,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Programa creado: {programa.codigo}",
    )
    return StandardResponse.ok(
        data=ProgramaResponse.model_validate(programa),
        message="Programa creado exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-008 — Consultar programa ─────────────────────────────
@router.get(
    "/{codigo}",
    response_model=StandardResponse[ProgramaResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar un programa académico por código",
)
async def consultar_programa(
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ProgramaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = ProgramaService(db)
    programa = await service.consultar_programa(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="consultar_programa",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=ProgramaResponse.model_validate(programa),
        message="Programa encontrado",
        request_id=request_id,
    )


# ── PRG-RF-009 — Listar programas ───────────────────────────────
@router.get(
    "",
    response_model=StandardResponse[ProgramaListResponse],
    status_code=status.HTTP_200_OK,
    summary="Listar programas académicos con filtros opcionales",
)
async def listar_programas(
    estado: Optional[str]  = Query(None, description="Filtrar por estado"),
    skip:   int            = Query(0,    ge=0,  description="Registros a omitir"),
    limit:  int            = Query(20,   ge=1, le=100, description="Límite de resultados"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ProgramaListResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = ProgramaService(db)
    items, total = await service.listar_programas(estado, skip, limit)
    registrar_log(
        request_id=request_id,
        funcionalidad="listar_programas",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=ProgramaListResponse(
            total=total,
            skip=skip,
            limit=limit,
            items=[ProgramaResponse.model_validate(p) for p in items],
        ),
        message=f"{total} programa(s) encontrado(s)",
        request_id=request_id,
    )


# ── PRG-RF-010 — Actualizar programa ────────────────────────────
@router.patch(
    "/{codigo}",
    response_model=StandardResponse[ProgramaResponse],
    status_code=status.HTTP_200_OK,
    summary="Actualizar datos de un programa académico",
)
async def actualizar_programa(
    body: ProgramaUpdate,
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_UPDATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ProgramaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = ProgramaService(db)
    programa = await service.actualizar_programa(codigo, body, request_id)
    registrar_log(
        request_id=request_id,
        funcionalidad="actualizar_programa",
        metodo="PATCH",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Programa actualizado: {codigo}",
    )
    return StandardResponse.ok(
        data=ProgramaResponse.model_validate(programa),
        message="Programa actualizado exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-011 — Desactivar programa ────────────────────────────
@router.patch(
    "/{codigo}/desactivar",
    response_model=StandardResponse[ProgramaResponse],
    status_code=status.HTTP_200_OK,
    summary="Desactivar un programa académico (soft delete)",
)
async def desactivar_programa(
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_DEACTIVATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[ProgramaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = ProgramaService(db)
    programa = await service.desactivar_programa(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="desactivar_programa",
        metodo="PATCH",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Programa desactivado: {codigo}",
    )
    return StandardResponse.ok(
        data=ProgramaResponse.model_validate(programa),
        message="Programa desactivado exitosamente",
        request_id=request_id,
    )