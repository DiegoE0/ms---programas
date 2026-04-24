from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.asignatura_repo import AsignaturaRepository
from app.repositories.programa_repo import ProgramaRepository
from app.schemas.asignatura import AsignaturaCreate, AsignaturaUpdate
from app.models.asignatura import Asignatura


class AsignaturaService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = AsignaturaRepository(db)
        self.prog_repo = ProgramaRepository(db)

    # ── Crear asignatura (PRG-RF-012) ───────────────────────────
    async def crear_asignatura(self, data: AsignaturaCreate) -> Asignatura:
        # PRG-RF-026 — Unicidad de código
        if await self.repo.codigo_exists(data.codigo):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe una asignatura con el código '{data.codigo}'",
            )

        # Verificar que el programa existe
        programa = await self.prog_repo.get_by_codigo(data.programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{data.programa_codigo}' no encontrado",
            )

        if programa.estado == "inactivo":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"No se pueden agregar asignaturas a un programa inactivo",
            )

        return await self.repo.create(data, programa.id)

    # ── Consultar asignatura (PRG-RF-013) ───────────────────────
    async def consultar_asignatura(self, codigo: str) -> Asignatura:
        asignatura = await self.repo.get_by_codigo(codigo)
        if not asignatura:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura '{codigo}' no encontrada",
            )
        return asignatura

    # ── Listar asignaturas de un programa (PRG-RF-014) ──────────
    async def listar_asignaturas(
        self,
        programa_codigo: str,
        semestre: int | None,
        estado: str | None,
    ) -> tuple[list[Asignatura], int]:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )
        return await self.repo.list_by_programa(
            programa_id=programa.id,
            semestre=semestre,
            estado=estado,
        )

    # ── Actualizar asignatura (PRG-RF-015) ──────────────────────
    async def actualizar_asignatura(
        self,
        codigo: str,
        data: AsignaturaUpdate,
    ) -> Asignatura:
        asignatura = await self.consultar_asignatura(codigo)
        return await self.repo.update(asignatura, data)

    # ── Listar activas para ms-horarios (PRG-RF-023) ────────────
    async def listar_activas_para_horarios(
        self,
        programa_codigo: str,
    ) -> tuple[list[Asignatura], int]:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )
        return await self.repo.list_activas_by_programa(programa.id)