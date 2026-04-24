import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.services.prerequisito_service import PrerequistoService
from app.schemas.prerequisito import PrerequistoCreate


def make_service():
    db = AsyncMock()
    return PrerequistoService(db)


def make_asignatura(id: int, codigo: str):
    mock = MagicMock()
    mock.id = id
    mock.codigo = codigo
    mock.nombre = f"Asignatura {codigo}"
    return mock


def make_prerequisito(asig_id: int, prereq_id: int, tipo: str = "obligatorio"):
    mock = MagicMock()
    mock.id = 1
    mock.asignatura_id = asig_id
    mock.asignatura_prerequisito_id = prereq_id
    mock.tipo = tipo
    return mock


# ── Tests detección de ciclos ────────────────────────────────────
class TestDeteccionCiclos:

    @pytest.mark.asyncio
    async def test_sin_ciclo(self):
        service = make_service()
        # A → B, queremos agregar B → C (sin ciclo)
        service.repo.get_prerequisitos_ids = AsyncMock(return_value=[])
        resultado = await service._genera_ciclo(
            asignatura_id=1,
            nuevo_prerequisito_id=2,
        )
        assert resultado is False

    @pytest.mark.asyncio
    async def test_ciclo_directo(self):
        """A requiere B, intentamos agregar B requiere A → ciclo"""
        service = make_service()
        # B tiene como prerrequisito a A
        service.repo.get_prerequisitos_ids = AsyncMock(return_value=[1])
        resultado = await service._genera_ciclo(
            asignatura_id=1,   # A
            nuevo_prerequisito_id=2,  # B
        )
        assert resultado is True

    @pytest.mark.asyncio
    async def test_ciclo_transitivo(self):
        """A→B→C, intentamos agregar C→A → ciclo transitivo"""
        service = make_service()

        async def mock_prereqs(asig_id):
            if asig_id == 3:   # C tiene prereq B
                return [2]
            if asig_id == 2:   # B tiene prereq A
                return [1]
            return []

        service.repo.get_prerequisitos_ids = mock_prereqs
        resultado = await service._genera_ciclo(
            asignatura_id=1,  # A
            nuevo_prerequisito_id=3,  # C
        )
        assert resultado is True

    @pytest.mark.asyncio
    async def test_sin_ciclo_cadena_larga(self):
        """A→B→C→D, agregar A→E no genera ciclo"""
        service = make_service()
        service.repo.get_prerequisitos_ids = AsyncMock(return_value=[])
        resultado = await service._genera_ciclo(
            asignatura_id=1,
            nuevo_prerequisito_id=5,
        )
        assert resultado is False


# ── Tests asignar prerrequisito ──────────────────────────────────
class TestAsignarPrerequisito:

    @pytest.mark.asyncio
    async def test_asignar_exitoso(self):
        service = make_service()
        service.asig_repo.get_by_codigo = AsyncMock(
            side_effect=[
                make_asignatura(1, "BDT-301"),
                make_asignatura(2, "PRG-201"),
            ]
        )
        service.repo.par_exists = AsyncMock(return_value=False)
        service._genera_ciclo = AsyncMock(return_value=False)
        service.repo.create = AsyncMock(
            return_value=make_prerequisito(1, 2)
        )
        data = PrerequistoCreate(
            asignatura_codigo="BDT-301",
            asignatura_prerequisito_codigo="PRG-201",
            tipo="obligatorio",
        )
        resultado = await service.asignar_prerequisito(data)
        assert resultado.asignatura_id == 1

    @pytest.mark.asyncio
    async def test_asignar_duplicado(self):
        service = make_service()
        service.asig_repo.get_by_codigo = AsyncMock(
            side_effect=[
                make_asignatura(1, "BDT-301"),
                make_asignatura(2, "PRG-201"),
            ]
        )
        service.repo.par_exists = AsyncMock(return_value=True)

        data = PrerequistoCreate(
            asignatura_codigo="BDT-301",
            asignatura_prerequisito_codigo="PRG-201",
            tipo="obligatorio",
        )
        with pytest.raises(HTTPException) as exc:
            await service.asignar_prerequisito(data)

        assert exc.value.status_code == 409

    @pytest.mark.asyncio
    async def test_asignar_genera_ciclo(self):
        service = make_service()
        service.asig_repo.get_by_codigo = AsyncMock(
            side_effect=[
                make_asignatura(1, "MAT-101"),
                make_asignatura(2, "MAT-201"),
            ]
        )
        service.repo.par_exists = AsyncMock(return_value=False)
        service._genera_ciclo = AsyncMock(return_value=True)

        data = PrerequistoCreate(
            asignatura_codigo="MAT-101",
            asignatura_prerequisito_codigo="MAT-201",
            tipo="obligatorio",
        )
        with pytest.raises(HTTPException) as exc:
            await service.asignar_prerequisito(data)

        assert exc.value.status_code == 422
        assert "ciclo" in exc.value.detail.lower()