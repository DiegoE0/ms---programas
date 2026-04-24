from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional

from app.models.prerequisito import Prerequisito


class PrerequistoRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Crear ───────────────────────────────────────────────────
    async def create(
        self,
        asignatura_id: int,
        asignatura_prerequisito_id: int,
        tipo: str,
    ) -> Prerequisito:
        prereq = Prerequisito(
            asignatura_id=asignatura_id,
            asignatura_prerequisito_id=asignatura_prerequisito_id,
            tipo=tipo,
        )
        self.db.add(prereq)
        await self.db.flush()
        await self.db.refresh(prereq)
        return prereq

    # ── Consultar par específico ────────────────────────────────
    async def get_par(
        self,
        asignatura_id: int,
        asignatura_prerequisito_id: int,
    ) -> Optional[Prerequisito]:
        result = await self.db.execute(
            select(Prerequisito).where(
                Prerequisito.asignatura_id == asignatura_id,
                Prerequisito.asignatura_prerequisito_id == asignatura_prerequisito_id,
            )
        )
        return result.scalar_one_or_none()

    # ── Listar prerrequisitos de una asignatura ─────────────────
    async def list_by_asignatura(
        self,
        asignatura_id: int,
        tipo: Optional[str] = None,
    ) -> tuple[list[Prerequisito], int]:
        query = select(Prerequisito).where(
            Prerequisito.asignatura_id == asignatura_id
        )
        if tipo:
            query = query.where(Prerequisito.tipo == tipo)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        result = await self.db.execute(query)
        return result.scalars().all(), total

    # ── Obtener todos los prerrequisitos de una asignatura ──────
    # (para detección de ciclos)
    async def get_prerequisitos_ids(
        self,
        asignatura_id: int,
    ) -> list[int]:
        result = await self.db.execute(
            select(Prerequisito.asignatura_prerequisito_id).where(
                Prerequisito.asignatura_id == asignatura_id
            )
        )
        return result.scalars().all()

    # ── Eliminar par (remover prerrequisito) ────────────────────
    async def delete(self, prereq: Prerequisito) -> None:
        await self.db.delete(prereq)
        await self.db.flush()

    # ── Verificar si par ya existe ──────────────────────────────
    async def par_exists(
        self,
        asignatura_id: int,
        asignatura_prerequisito_id: int,
    ) -> bool:
        result = await self.get_par(asignatura_id, asignatura_prerequisito_id)
        return result is not None