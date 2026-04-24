import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from fastapi import HTTPException

from app.services.programa_service import ProgramaService
from app.schemas.programa import ProgramaCreate, ProgramaUpdate


# ── Helpers ─────────────────────────────────────────────────────
def make_service(db=None):
    db = db or AsyncMock()
    return ProgramaService(db)


def make_programa_mock(**kwargs):
    defaults = {
        "id":                   1,
        "codigo":               "ING-SIS",
        "nombre":               "Ingeniería de Sistemas",
        "descripcion":          "Desc",
        "duracion_semestres":   10,
        "total_creditos":       160,
        "estado":               "activo",
        "coordinador_usuario_id": 1,
    }
    defaults.update(kwargs)
    mock = MagicMock()
    for k, v in defaults.items():
        setattr(mock, k, v)
    return mock


# ── Tests crear programa ─────────────────────────────────────────
class TestCrearPrograma:

    @pytest.mark.asyncio
    async def test_crear_programa_exitoso(self):
        service = make_service()
        service.repo.codigo_exists = AsyncMock(return_value=False)
        service.repo.create = AsyncMock(return_value=make_programa_mock())
        service._verificar_coordinador = AsyncMock()

        data = ProgramaCreate(
            codigo="ING-SIS",
            nombre="Ingeniería de Sistemas",
            descripcion="Desc",
            duracion_semestres=10,
            total_creditos=160,
            estado="activo",
            coordinador_id=1,
        )
        resultado = await service.crear_programa(data, "PRG-123")

        assert resultado.codigo == "ING-SIS"
        service.repo.create.assert_called_once()

    @pytest.mark.asyncio
    async def test_crear_programa_codigo_duplicado(self):
        service = make_service()
        service.repo.codigo_exists = AsyncMock(return_value=True)

        data = ProgramaCreate(
            codigo="ING-SIS",
            nombre="Ingeniería de Sistemas",
            descripcion="Desc",
            duracion_semestres=10,
            total_creditos=160,
            estado="activo",
            coordinador_id=1,
        )
        with pytest.raises(HTTPException) as exc:
            await service.crear_programa(data, "PRG-123")

        assert exc.value.status_code == 409
        assert "ING-SIS" in exc.value.detail


# ── Tests consultar programa ─────────────────────────────────────
class TestConsultarPrograma:

    @pytest.mark.asyncio
    async def test_consultar_existente(self):
        service = make_service()
        service.repo.get_by_codigo = AsyncMock(
            return_value=make_programa_mock()
        )
        resultado = await service.consultar_programa("ING-SIS")
        assert resultado.codigo == "ING-SIS"

    @pytest.mark.asyncio
    async def test_consultar_no_existente(self):
        service = make_service()
        service.repo.get_by_codigo = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc:
            await service.consultar_programa("NO-EXISTE")

        assert exc.value.status_code == 404


# ── Tests desactivar programa ────────────────────────────────────
class TestDesactivarPrograma:

    @pytest.mark.asyncio
    async def test_desactivar_activo(self):
        service = make_service()
        programa = make_programa_mock(estado="activo")
        service.repo.get_by_codigo = AsyncMock(return_value=programa)
        service.repo.deactivate = AsyncMock(
            return_value=make_programa_mock(estado="inactivo")
        )
        resultado = await service.desactivar_programa("ING-SIS")
        assert resultado.estado == "inactivo"

    @pytest.mark.asyncio
    async def test_desactivar_ya_inactivo(self):
        service = make_service()
        service.repo.get_by_codigo = AsyncMock(
            return_value=make_programa_mock(estado="inactivo")
        )
        with pytest.raises(HTTPException) as exc:
            await service.desactivar_programa("ING-SIS")

        assert exc.value.status_code == 422