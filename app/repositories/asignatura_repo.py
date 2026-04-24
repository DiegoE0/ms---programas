from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.models.asignatura import Asignatura
from app.schemas.asignatura import AsignaturaCreate, AsignaturaUpdate


class AsignaturaRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Crear ───────────────────────────────────────────────────
    async def create(
        self,
        data: AsignaturaCreate,
        programa_id: int,
    ) -> Asignatura:
        asignatura = Asignatura(
            codigo=data.codigo,
            nombre=data.nombre,
            descripcion=data.descripcion,
            creditos=data.creditos,
            semestre_sugerido=data.semestre_sugerido,
            programa_id=programa_id,
            horas_semanales=data.horas_semanales,
            tipo=data.tipo.value,
            estado=data.estado.value,
        )
        self.db.add(asignatura)
        await self.db.flush()
        await self.db.refresh(asignatura)
        return asignatura

    # ── Consultar por código ────────────────────────────────────
    async def get_by_codigo(self, codigo: str) -> Optional[Asignatura]:
        result = await self.db.execute(
            select(Asignatura).where(Asignatura.codigo == codigo)
        )
        return result.scalar_one_or_none()

    # ── Consultar por id ────────────────────────────────────────
    async def get_by_id(self, asignatura_id: int) -> Optional[Asignatura]:
        result = await self.db.execute(
            select(Asignatura).where(Asignatura.id == asignatura_id)
        )
        return result.scalar_one_or_none()

    # ── Listar por programa con filtros opcionales ──────────────
    async def list_by_programa(
        self,
        programa_id: int,
        semestre: Optional[int] = None,
        estado: Optional[str] = None,
    ) -> tuple[list[Asignatura], int]:
        query = select(Asignatura).where(
            Asignatura.programa_id == programa_id
        )
        if semestre:
            query = query.where(Asignatura.semestre_sugerido == semestre)
        if estado:
            query = query.where(Asignatura.estado == estado)

        count_query = select(func.count()).select_from(
            query.subquery()
        )
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = query.order_by(
            Asignatura.semestre_sugerido, Asignatura.nombre
        )
        result = await self.db.execute(query)
        return result.scalars().all(), total

    # ── Actualizar ──────────────────────────────────────────────
    async def update(
        self,
        asignatura: Asignatura,
        data: AsignaturaUpdate,
    ) -> Asignatura:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if hasattr(asignatura, field):
                setattr(
                    asignatura,
                    field,
                    value.value if hasattr(value, "value") else value,
                )
        await self.db.flush()
        await self.db.refresh(asignatura)
        return asignatura

    # ── Verificar unicidad de código ────────────────────────────
    async def codigo_exists(
        self,
        codigo: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        query = select(Asignatura).where(Asignatura.codigo == codigo)
        if exclude_id:
            query = query.where(Asignatura.id != exclude_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None

    # ── Listar activas de un programa (S2S para ms-horarios) ────
    async def list_activas_by_programa(
        self,
        programa_id: int,
    ) -> tuple[list[Asignatura], int]:
        return await self.list_by_programa(
            programa_id=programa_id,
            estado="activo",
        )