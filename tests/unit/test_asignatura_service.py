import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.services.asignatura_service import AsignaturaService
from app.schemas.asignatura import AsignaturaCreate


def make_service():
    return AsignaturaService(AsyncMock())


def make_programa(estado="activo"):
    mock = MagicMock()
    mock.id = 1
    mock.codigo = "ING-SIS"
    mock.estado = estado
    return mock


def make_asignatura(**kwargs):
    defaults = {
        "id": 1, "codigo": "MAT-101",
        "nombre": "Cálculo Diferencial",
        "creditos": 4, "semestre_sugerido": 1,
        "programa_id": 1, "horas_semanales": 4,
        "tipo": "teorica", "estado": "activo",
    }
    defaults.update(kwargs)
    mock = MagicMock()
    for k, v in defaults.items():
        setattr(mock, k, v)
    return mock


class TestCrearAsignatura:

    @pytest.mark.asyncio
    async def test_crear_exitoso(self):
        service = make_service()
        service.repo.codigo_exists = AsyncMock(return_value=False)
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa()
        )
        service.repo.create = AsyncMock(return_value=make_asignatura())

        data = AsignaturaCreate(
            codigo="MAT-101",
            nombre="Cálculo Diferencial",
            descripcion="Desc",
            creditos=4,
            semestre_sugerido=1,
            programa_codigo="ING-SIS",
            horas_semanales=4,
            tipo="teorica",
            estado="activo",
        )
        resultado = await service.crear_asignatura(data)
        assert resultado.codigo == "MAT-101"

    @pytest.mark.asyncio
    async def test_crear_programa_inactivo(self):
        service = make_service()
        service.repo.codigo_exists = AsyncMock(return_value=False)
        service.prog_repo.get_by_codigo = AsyncMock(
            return_value=make_programa(estado="inactivo")
        )
        data = AsignaturaCreate(
            codigo="MAT-101",
            nombre="Cálculo Diferencial",
            descripcion="Desc",
            creditos=4,
            semestre_sugerido=1,
            programa_codigo="ING-SIS",
            horas_semanales=4,
            tipo="teorica",
            estado="activo",
        )
        with pytest.raises(HTTPException) as exc:
            await service.crear_asignatura(data)

        assert exc.value.status_code == 422

    @pytest.mark.asyncio
    async def test_crear_codigo_duplicado(self):
        service = make_service()
        service.repo.codigo_exists = AsyncMock(return_value=True)

        data = AsignaturaCreate(
            codigo="MAT-101",
            nombre="Cálculo Diferencial",
            descripcion="Desc",
            creditos=4,
            semestre_sugerido=1,
            programa_codigo="ING-SIS",
            horas_semanales=4,
            tipo="teorica",
            estado="activo",
        )
        with pytest.raises(HTTPException) as exc:
            await service.crear_asignatura(data)

        assert exc.value.status_code == 409


class TestConsultarAsignatura:

    @pytest.mark.asyncio
    async def test_consultar_existente(self):
        service = make_service()
        service.repo.get_by_codigo = AsyncMock(
            return_value=make_asignatura()
        )
        resultado = await service.consultar_asignatura("MAT-101")
        assert resultado.codigo == "MAT-101"

    @pytest.mark.asyncio
    async def test_consultar_no_existente(self):
        service = make_service()
        service.repo.get_by_codigo = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc:
            await service.consultar_asignatura("NO-EXISTE")

        assert exc.value.status_code == 404