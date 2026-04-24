from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.models.version_malla import VersionMalla
from app.schemas.malla import VersionMallaCreate


class MallaRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Crear versión ───────────────────────────────────────────
    async def create(
        self,
        programa_id: int,
        data: VersionMallaCreate,
        creado_por_usuario_id: int,
    ) -> VersionMalla:
        version = VersionMalla(
            programa_id=programa_id,
            version_id=data.version_id,
            fecha_vigencia_inicio=data.fecha_vigencia_inicio,
            fecha_vigencia_fin=None,
            estado="borrador",
            descripcion_cambios=data.descripcion_cambios,
            creado_por_usuario_id=creado_por_usuario_id,
        )
        self.db.add(version)
        await self.db.flush()
        await self.db.refresh(version)
        return version

    # ── Consultar por id ────────────────────────────────────────
    async def get_by_id(self, version_id: int) -> Optional[VersionMalla]:
        result = await self.db.execute(
            select(VersionMalla).where(VersionMalla.id == version_id)
        )
        return result.scalar_one_or_none()

    # ── Consultar versión vigente de un programa ────────────────
    async def get_vigente(
        self,
        programa_id: int,
    ) -> Optional[VersionMalla]:
        result = await self.db.execute(
            select(VersionMalla).where(
                VersionMalla.programa_id == programa_id,
                VersionMalla.estado == "vigente",
            )
        )
        return result.scalar_one_or_none()

    # ── Listar historial de versiones de un programa ────────────
    async def list_by_programa(
        self,
        programa_id: int,
    ) -> tuple[list[VersionMalla], int]:
        query = select(VersionMalla).where(
            VersionMalla.programa_id == programa_id
        ).order_by(VersionMalla.fecha_vigencia_inicio.desc())

        count_query = select(func.count()).select_from(
            VersionMalla
        ).where(VersionMalla.programa_id == programa_id)

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        result = await self.db.execute(query)
        return result.scalars().all(), total

    # ── Activar versión (pone vigente y archiva la anterior) ────
    async def activar_version(
        self,
        nueva_version: VersionMalla,
        programa_id: int,
    ) -> VersionMalla:
        # Archivar la versión vigente actual si existe
        actual_vigente = await self.get_vigente(programa_id)
        if actual_vigente and actual_vigente.id != nueva_version.id:
            actual_vigente.estado = "historica"
            from datetime import date
            actual_vigente.fecha_vigencia_fin = date.today()
            await self.db.flush()

        # Activar la nueva versión
        nueva_version.estado = "vigente"
        nueva_version.fecha_vigencia_fin = None
        await self.db.flush()
        await self.db.refresh(nueva_version)
        return nueva_version

    # ── Verificar si version_id ya existe en el programa ───────
    async def version_id_exists(
        self,
        programa_id: int,
        version_id: str,
    ) -> bool:
        result = await self.db.execute(
            select(VersionMalla).where(
                VersionMalla.programa_id == programa_id,
                VersionMalla.version_id == version_id,
            )
        )
        return result.scalar_one_or_none() is not None