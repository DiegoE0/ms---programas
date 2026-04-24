from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

from app.repositories.programa_repo import ProgramaRepository
from app.schemas.programa import ProgramaCreate, ProgramaUpdate
from app.models.programa import Programa
from app.core.config import get_settings

settings = get_settings()


class ProgramaService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = ProgramaRepository(db)

    # ── Crear programa (PRG-RF-007) ─────────────────────────────
    async def crear_programa(
        self,
        data: ProgramaCreate,
        request_id: str,
    ) -> Programa:
        # PRG-RF-025 — Unicidad de código
        if await self.repo.codigo_exists(data.codigo):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe un programa con el código '{data.codigo}'",
            )

        # PRG-RF-007 — Verificar coordinador en ms-usuarios
        await self._verificar_coordinador(data.coordinador_id, request_id)

        return await self.repo.create(data)

    # ── Consultar programa (PRG-RF-008) ─────────────────────────
    async def consultar_programa(self, codigo: str) -> Programa:
        programa = await self.repo.get_by_codigo(codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{codigo}' no encontrado",
            )
        return programa

    # ── Listar programas (PRG-RF-009) ───────────────────────────
    async def listar_programas(
        self,
        estado: str | None,
        skip: int,
        limit: int,
    ) -> tuple[list[Programa], int]:
        return await self.repo.list(estado=estado, skip=skip, limit=limit)

    # ── Actualizar programa (PRG-RF-010) ────────────────────────
    async def actualizar_programa(
        self,
        codigo: str,
        data: ProgramaUpdate,
        request_id: str,
    ) -> Programa:
        programa = await self.consultar_programa(codigo)

        # Validar nuevo coordinador si se está cambiando
        if data.coordinador_id is not None:
            await self._verificar_coordinador(data.coordinador_id, request_id)

        # No se puede reactivar un programa inactivo desde este endpoint
        if programa.estado == "inactivo" and data.estado is not None:
            if data.estado.value != "inactivo":
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail="Un programa inactivo no puede cambiar de estado desde este endpoint. Use el flujo de reactivación.",
                )

        return await self.repo.update(programa, data)

    # ── Desactivar programa (PRG-RF-011) ────────────────────────
    async def desactivar_programa(self, codigo: str) -> Programa:
        programa = await self.consultar_programa(codigo)

        if programa.estado == "inactivo":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"El programa '{codigo}' ya está inactivo",
            )

        return await self.repo.deactivate(programa)

    # ── Verificar coordinador en ms-usuarios ────────────────────
    async def _verificar_coordinador(
        self,
        coordinador_id: int,
        request_id: str,
    ) -> None:
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(
                    f"{settings.USUARIOS_SERVICE_URL}/api/v1/usuarios/{coordinador_id}",
                    headers={"X-Request-ID": request_id},
                )
            if resp.status_code == 404:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"El coordinador con id={coordinador_id} no existe en ms-usuarios",
                )
            if resp.status_code != 200:
                raise HTTPException(
                    status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                    detail="ms-usuarios no disponible para verificar coordinador",
                )
            usuario = resp.json().get("data", {})
            if not usuario.get("activo", True) is True:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"El coordinador con id={coordinador_id} está inactivo",
                )
        except httpx.RequestError:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="ms-usuarios no disponible",
            )