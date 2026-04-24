import time
from typing import Optional
from fastapi import APIRouter, Depends, Header, Query, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.core.dependencies import require_permission
from app.core.request_id import resolve_request_id
from app.core.responses import StandardResponse
from app.schemas.malla import (
    VersionMallaCreate, VersionMallaResponse,
    VersionMallaListResponse, MallaCurricularResponse,
)
from app.services.malla_service import MallaService
from app.services.auditoria_client import registrar_log

router = APIRouter(tags=["malla"])


# ── PRG-RF-019 — Consultar malla curricular ─────────────────────
@router.get(
    "/programas/{codigo}/malla",
    response_model=StandardResponse[MallaCurricularResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar la malla curricular completa de un programa",
)
async def consultar_malla(
    codigo: str = Path(..., description="Código del programa"),
    version: Optional[str] = Query(None, description="ID de versión específica"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_CURRICULUM_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[MallaCurricularResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = MallaService(db)
    malla = await service.consultar_malla(codigo, version)
    registrar_log(
        request_id=request_id,
        funcionalidad="consultar_malla",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=MallaCurricularResponse(**malla),
        message="Malla curricular consultada exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-020 — Crear versión de malla ─────────────────────────
@router.post(
    "/programas/{codigo}/versiones",
    response_model=StandardResponse[VersionMallaResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Crear una nueva versión de malla curricular",
)
async def crear_version(
    body: VersionMallaCreate,
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_VERSION_CREATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[VersionMallaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = MallaService(db)
    version = await service.crear_version(
        programa_codigo=codigo,
        data=body,
        usuario_id=current_user.get("sub", 0),
    )
    registrar_log(
        request_id=request_id,
        funcionalidad="crear_version_malla",
        metodo="POST",
        codigo_respuesta=201,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Versión {body.version_id} creada para {codigo}",
    )
    return StandardResponse.ok(
        data=VersionMallaResponse.model_validate(version),
        message="Versión de malla creada exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-021 — Activar versión de malla ───────────────────────
@router.patch(
    "/programas/{codigo}/versiones/{version_id}/activar",
    response_model=StandardResponse[VersionMallaResponse],
    status_code=status.HTTP_200_OK,
    summary="Activar una versión de malla curricular",
)
async def activar_version(
    codigo: str     = Path(..., description="Código del programa"),
    version_id: int = Path(..., description="ID interno de la versión"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_VERSION_ACTIVATE")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[VersionMallaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = MallaService(db)
    version = await service.activar_version(codigo, version_id)
    registrar_log(
        request_id=request_id,
        funcionalidad="activar_version_malla",
        metodo="PATCH",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
        detalle=f"Versión id={version_id} activada en {codigo}",
    )
    return StandardResponse.ok(
        data=VersionMallaResponse.model_validate(version),
        message="Versión activada exitosamente",
        request_id=request_id,
    )


# ── PRG-RF-022 — Historial de versiones ─────────────────────────
@router.get(
    "/programas/{codigo}/versiones",
    response_model=StandardResponse[VersionMallaListResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar el historial de versiones de malla de un programa",
)
async def historial_versiones(
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_VERSION_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[VersionMallaListResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = MallaService(db)
    items, total = await service.historial_versiones(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="historial_versiones",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=VersionMallaListResponse(
            programa_codigo=codigo,
            total=total,
            items=[VersionMallaResponse.model_validate(v) for v in items],
        ),
        message=f"{total} versión(es) encontrada(s)",
        request_id=request_id,
    )


# ── PRG-RF-028 — Versión vigente ────────────────────────────────
@router.get(
    "/programas/{codigo}/versiones/vigente",
    response_model=StandardResponse[VersionMallaResponse],
    status_code=status.HTTP_200_OK,
    summary="Consultar la versión de malla vigente de un programa",
)
async def version_vigente(
    codigo: str = Path(..., description="Código del programa"),
    x_request_id: Optional[str] = Header(None, alias="X-Request-ID"),
    current_user: dict = Depends(require_permission("PRG_VERSION_READ")),
    db: AsyncSession = Depends(get_db),
) -> StandardResponse[VersionMallaResponse]:
    inicio = time.time()
    request_id = resolve_request_id(x_request_id)
    service = MallaService(db)
    version = await service.version_vigente(codigo)
    registrar_log(
        request_id=request_id,
        funcionalidad="version_vigente",
        metodo="GET",
        codigo_respuesta=200,
        duracion_ms=int((time.time() - inicio) * 1000),
        usuario_id=current_user.get("sub"),
    )
    return StandardResponse.ok(
        data=VersionMallaResponse.model_validate(version),
        message="Versión vigente encontrada",
        request_id=request_id,
    )