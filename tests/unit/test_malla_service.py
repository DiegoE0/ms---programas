import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.services.malla_service import MallaService
from app.schemas.malla import VersionMallaCreate
from datetime import date


def make_service():
    return MallaService(AsyncMock())


def make_programa():
    mock = MagicMock()
    mock.id = 1
    mock.codigo = "ING-SIS"
    mock.nombre = "Ingeniería de Sistemas"
    mock.duracion_semestres = 10
    mock.total_creditos = 160
    return mock


def make_version(estado="borrador", version_id_str="2026-v1"):
    mock = MagicMock()
    mock.id = 1
    mock.programa_id = 1
    mock.version_id = version_id_str
    mock.estado = estado
    mock.fecha_vigencia_inicio = date(2026, 8, 1)
    mock.fecha_vigencia_fin = None
    return mock


class TestCrearVersion:

    @pytest.mark.asyncio
    async def test_crear_exitosa(self):
        service = make_service()
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        service.repo.version_id_exists = AsyncMock(return_value=False)
        service.repo.create = AsyncMock(return_value=make_version())

        data = VersionMallaCreate(
            version_id="2026-v1",
            fecha_vigencia_inicio=date(2026, 8, 1),
            descripcion_cambios="Nueva versión",
        )
        resultado = await service.crear_version("ING-SIS", data, 1)
        assert resultado.version_id == "2026-v1"

    @pytest.mark.asyncio
    async def test_crear_version_duplicada(self):
        service = make_service()
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        service.repo.version_id_exists = AsyncMock(return_value=True)

        data = VersionMallaCreate(
            version_id="2026-v1",
            fecha_vigencia_inicio=date(2026, 8, 1),
        )
        with pytest.raises(HTTPException) as exc:
            await service.crear_version("ING-SIS", data, 1)

        assert exc.value.status_code == 409


class TestActivarVersion:

    @pytest.mark.asyncio
    async def test_activar_borrador(self):
        service = make_service()
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        version = make_version(estado="borrador")
        service.repo.get_by_id = AsyncMock(return_value=version)
        service.repo.activar_version = AsyncMock(
            return_value=make_version(estado="vigente")
        )
        resultado = await service.activar_version("ING-SIS", 1)
        assert resultado.estado == "vigente"

    @pytest.mark.asyncio
    async def test_activar_ya_vigente(self):
        service = make_service()
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        service.repo.get_by_id = AsyncMock(
            return_value=make_version(estado="vigente")
        )
        with pytest.raises(HTTPException) as exc:
            await service.activar_version("ING-SIS", 1)

        assert exc.value.status_code == 422

    @pytest.mark.asyncio
    async def test_activar_historica(self):
        service = make_service()
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        service.repo.get_by_id = AsyncMock(
            return_value=make_version(estado="historica")
        )
        with pytest.raises(HTTPException) as exc:
            await service.activar_version("ING-SIS", 1)

        assert exc.value.status_code == 422