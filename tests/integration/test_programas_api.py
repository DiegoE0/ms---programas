import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock


HEADERS = {"Authorization": "Bearer test-token"}


class TestCrearPrograma:

    @pytest.mark.asyncio
    async def test_crear_programa_sin_token(self, client: AsyncClient):
        resp = await client.post(
            "/api/v1/programas",
            json={
                "codigo": "ING-SIS",
                "nombre": "Ingeniería de Sistemas",
                "descripcion": "Desc",
                "duracion_semestres": 10,
                "total_creditos": 160,
                "estado": "activo",
                "coordinador_id": 1,
            },
        )
        # Sin token debe retornar 422 (falta header) o 401
        assert resp.status_code in [401, 422]

    @pytest.mark.asyncio
    async def test_health_check(self, client: AsyncClient):
        resp = await client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["service"] == "ms-programas"


class TestListarProgramas:

    @pytest.mark.asyncio
    async def test_listar_sin_token_retorna_401_o_422(
        self, client: AsyncClient
    ):
        resp = await client.get("/api/v1/programas")
        assert resp.status_code in [401, 422]


class TestConsultarPrograma:

    @pytest.mark.asyncio
    async def test_consultar_sin_token(self, client: AsyncClient):
        resp = await client.get("/api/v1/programas/ING-SIS")
        assert resp.status_code in [401, 422]