import pytest
from httpx import AsyncClient


class TestEndpointsInternos:

    @pytest.mark.asyncio
    async def test_asignaturas_horarios_sin_token(
        self, client: AsyncClient
    ):
        resp = await client.get(
            "/api/v1/interno/programas/ING-SIS/asignaturas/activas",
        )
        # Sin X-App-Token debe retornar 422
        assert resp.status_code == 422

    @pytest.mark.asyncio
    async def test_validar_prerequisitos_sin_token(
        self, client: AsyncClient
    ):
        resp = await client.post(
            "/api/v1/interno/asignaturas/validar-prerequisitos",
            json={
                "asignatura_codigo": "BDT-301",
                "estudiante_id": 1,
                "asignaturas_aprobadas": ["PRG-101"],
            },
        )
        assert resp.status_code == 422