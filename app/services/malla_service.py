from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.malla_repo import MallaRepository
from app.repositories.programa_repo import ProgramaRepository
from app.repositories.asignatura_repo import AsignaturaRepository
from app.repositories.creditos_repo import CreditosRepository
from app.schemas.malla import VersionMallaCreate
from app.models.version_malla import VersionMalla


class MallaService:

    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = MallaRepository(db)
        self.prog_repo = ProgramaRepository(db)
        self.asig_repo = AsignaturaRepository(db)
        self.cred_repo = CreditosRepository(db)

    # ── Consultar malla completa (PRG-RF-019) ───────────────────
    async def consultar_malla(
        self,
        programa_codigo: str,
        version: str | None,
    ) -> dict:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )

        # Versión a mostrar
        if version:
            versiones, _ = await self.repo.list_by_programa(programa.id)
            version_obj = next(
                (v for v in versiones if v.version_id == version), None
            )
            if not version_obj:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Versión '{version}' no encontrada para el programa '{programa_codigo}'",
                )
        else:
            version_obj = await self.repo.get_vigente(programa.id)

        # Asignaturas agrupadas por semestre
        asignaturas, _ = await self.asig_repo.list_by_programa(programa.id)
        configs = await self.cred_repo.list_by_programa(programa.id)
        config_map = {c.semestre: c for c in configs}

        semestres_map: dict[int, list] = {}
        for asig in asignaturas:
            semestres_map.setdefault(asig.semestre_sugerido, []).append(asig)

        semestres = []
        for num in sorted(semestres_map.keys()):
            cfg = config_map.get(num)
            semestres.append({
                "semestre":         num,
                "creditos_minimos": cfg.creditos_minimos if cfg else None,
                "creditos_maximos": cfg.creditos_maximos if cfg else None,
                "asignaturas":      semestres_map[num],
            })

        return {
            "programa_codigo": programa.codigo,
            "programa_nombre": programa.nombre,
            "version_activa":  version_obj,
            "total_semestres": programa.duracion_semestres,
            "total_creditos":  programa.total_creditos,
            "semestres":       semestres,
        }

    # ── Crear versión de malla (PRG-RF-020) ─────────────────────
    async def crear_version(
        self,
        programa_codigo: str,
        data: VersionMallaCreate,
        usuario_id: int,
    ) -> VersionMalla:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )

        # PRG-RF-020 — Unicidad de version_id por programa
        if await self.repo.version_id_exists(programa.id, data.version_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Ya existe la versión '{data.version_id}' para el programa '{programa_codigo}'",
            )

        return await self.repo.create(
            programa_id=programa.id,
            data=data,
            creado_por_usuario_id=usuario_id,
        )

    # ── Activar versión de malla (PRG-RF-021) ───────────────────
    async def activar_version(
        self,
        programa_codigo: str,
        version_id: int,
    ) -> VersionMalla:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )

        version = await self.repo.get_by_id(version_id)
        if not version or version.programa_id != programa.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Versión id={version_id} no encontrada para el programa '{programa_codigo}'",
            )

        if version.estado == "vigente":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Esta versión ya es la vigente",
            )

        if version.estado == "historica":
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No se puede activar una versión histórica",
            )

        return await self.repo.activar_version(version, programa.id)

    # ── Historial de versiones (PRG-RF-022) ─────────────────────
    async def historial_versiones(
        self,
        programa_codigo: str,
    ) -> tuple[list[VersionMalla], int]:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )
        return await self.repo.list_by_programa(programa.id)

    # ── Versión vigente (PRG-RF-028) ────────────────────────────
    async def version_vigente(
        self,
        programa_codigo: str,
    ) -> VersionMalla:
        programa = await self.prog_repo.get_by_codigo(programa_codigo)
        if not programa:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Programa '{programa_codigo}' no encontrado",
            )
        version = await self.repo.get_vigente(programa.id)
        if not version:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"El programa '{programa_codigo}' no tiene versión vigente",
            )
        return version