from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.models.programa import Programa
from app.schemas.programa import ProgramaCreate, ProgramaUpdate


class ProgramaRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Crear ──────────────────────────────────────────────────
    async def create(self, data: ProgramaCreate) -> Programa:
        programa = Programa(
            codigo=data.codigo,
            nombre=data.nombre,
            descripcion=data.descripcion,
            duracion_semestres=data.duracion_semestres,
            total_creditos=data.total_creditos,
            estado=data.estado.value,
            coordinador_usuario_id=data.coordinador_id,
        )
        self.db.add(programa)
        await self.db.flush()
        await self.db.refresh(programa)
        return programa

    # ── Consultar por código ────────────────────────────────────
    async def get_by_codigo(self, codigo: str) -> Optional[Programa]:
        result = await self.db.execute(
            select(Programa).where(Programa.codigo == codigo)
        )
        return result.scalar_one_or_none()

    # ── Consultar por id ────────────────────────────────────────
    async def get_by_id(self, programa_id: int) -> Optional[Programa]:
        result = await self.db.execute(
            select(Programa).where(Programa.id == programa_id)
        )
        return result.scalar_one_or_none()

    # ── Listar con filtros opcionales ───────────────────────────
    async def list(
        self,
        estado: Optional[str] = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Programa], int]:
        query = select(Programa)
        count_query = select(func.count()).select_from(Programa)

        if estado:
            query = query.where(Programa.estado == estado)
            count_query = count_query.where(Programa.estado == estado)

        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = query.offset(skip).limit(limit).order_by(Programa.nombre)
        result = await self.db.execute(query)
        return result.scalars().all(), total

    # ── Actualizar ──────────────────────────────────────────────
    async def update(
        self,
        programa: Programa,
        data: ProgramaUpdate,
    ) -> Programa:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            # coordinador_id en schema → coordinador_usuario_id en modelo
            if field == "coordinador_id":
                setattr(programa, "coordinador_usuario_id", value)
            elif hasattr(programa, field):
                setattr(
                    programa,
                    field,
                    value.value if hasattr(value, "value") else value,
                )
        await self.db.flush()
        await self.db.refresh(programa)
        return programa

    # ── Desactivar (soft delete) ────────────────────────────────
    async def deactivate(self, programa: Programa) -> Programa:
        programa.estado = "inactivo"
        await self.db.flush()
        await self.db.refresh(programa)
        return programa

    # ── Verificar unicidad de código ────────────────────────────
    async def codigo_exists(
        self,
        codigo: str,
        exclude_id: Optional[int] = None,
    ) -> bool:
        query = select(Programa).where(Programa.codigo == codigo)
        if exclude_id:
            query = query.where(Programa.id != exclude_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none() is not None