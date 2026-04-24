from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.prerequisito_repo import PrerequistoRepository
from app.repositories.asignatura_repo import AsignaturaRepository
from app.schemas.prerequisito import PrerequistoCreate
from app.models.prerequisito import Prerequisito


class PrerequistoService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = PrerequistoRepository(db)
        self.asig_repo = AsignaturaRepository(db)

    # ── Asignar prerrequisito (PRG-RF-016) ──────────────────────
    async def asignar_prerequisito(
        self,
        data: PrerequistoCreate,
    ) -> Prerequisito:
        # Verificar que ambas asignaturas existen
        asignatura = await self.asig_repo.get_by_codigo(
            data.asignatura_codigo
        )
        if not asignatura:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura '{data.asignatura_codigo}' no encontrada",
            )

        prerequisito = await self.asig_repo.get_by_codigo(
            data.asignatura_prerequisito_codigo
        )
        if not prerequisito:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura prerrequisito '{data.asignatura_prerequisito_codigo}' no encontrada",
            )

        # PRG-RF-016 — No duplicados
        if await self.repo.par_exists(asignatura.id, prerequisito.id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El prerrequisito ya está asignado",
            )

        # PRG-RF-024 — Detección de ciclos
        if await self._genera_ciclo(asignatura.id, prerequisito.id):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=(
                    f"Asignar '{data.asignatura_prerequisito_codigo}' como "
                    f"prerrequisito de '{data.asignatura_codigo}' generaría "
                    f"un ciclo de dependencias"
                ),
            )

        return await self.repo.create(
            asignatura_id=asignatura.id,
            asignatura_prerequisito_id=prerequisito.id,
            tipo=data.tipo.value,
        )

    # ── Remover prerrequisito (PRG-RF-017) ──────────────────────
    async def remover_prerequisito(
        self,
        asignatura_codigo: str,
        prereq_codigo: str,
    ) -> None:
        asignatura = await self.asig_repo.get_by_codigo(asignatura_codigo)
        if not asignatura:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura '{asignatura_codigo}' no encontrada",
            )

        prerequisito = await self.asig_repo.get_by_codigo(prereq_codigo)
        if not prerequisito:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura prerrequisito '{prereq_codigo}' no encontrada",
            )

        par = await self.repo.get_par(asignatura.id, prerequisito.id)
        if not par:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El prerrequisito no existe",
            )

        await self.repo.delete(par)

    # ── Consultar prerrequisitos (PRG-RF-018) ───────────────────
    async def consultar_prerequisitos(
        self,
        asignatura_codigo: str,
        tipo: str | None,
    ) -> tuple[list[Prerequisito], int]:
        asignatura = await self.asig_repo.get_by_codigo(asignatura_codigo)
        if not asignatura:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura '{asignatura_codigo}' no encontrada",
            )
        return await self.repo.list_by_asignatura(
            asignatura_id=asignatura.id,
            tipo=tipo,
        )

    # ── Validar prerrequisitos para matrícula (PRG-RF-024) ──────
    async def validar_para_matricula(
        self,
        asignatura_codigo: str,
        asignaturas_aprobadas: list[str],
    ) -> tuple[bool, list[dict]]:
        asignatura = await self.asig_repo.get_by_codigo(asignatura_codigo)
        if not asignatura:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Asignatura '{asignatura_codigo}' no encontrada",
            )

        prerequisitos, _ = await self.repo.list_by_asignatura(
            asignatura_id=asignatura.id,
            tipo="obligatorio",
        )

        pendientes = []
        for prereq in prerequisitos:
            asig_prereq = await self.asig_repo.get_by_id(
                prereq.asignatura_prerequisito_id
            )
            if asig_prereq and asig_prereq.codigo not in asignaturas_aprobadas:
                pendientes.append({
                    "codigo": asig_prereq.codigo,
                    "nombre": asig_prereq.nombre,
                    "tipo":   "obligatorio",
                })

        return len(pendientes) == 0, pendientes

    # ── Detección de ciclos (DFS iterativo) ─────────────────────
    async def _genera_ciclo(
        self,
        asignatura_id: int,
        nuevo_prerequisito_id: int,
    ) -> bool:
        """
        Verifica si agregar nuevo_prerequisito_id como prerrequisito
        de asignatura_id generaría un ciclo.
        Estrategia: desde nuevo_prerequisito_id, recorre sus
        prerrequisitos en profundidad. Si en algún nivel encuentra
        asignatura_id, hay ciclo.
        """
        visitados: set[int] = set()
        pila: list[int] = [nuevo_prerequisito_id]

        while pila:
            actual = pila.pop()
            if actual == asignatura_id:
                return True
            if actual in visitados:
                continue
            visitados.add(actual)
            hijos = await self.repo.get_prerequisitos_ids(actual)
            pila.extend(hijos)

        return False