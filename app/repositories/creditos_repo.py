from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from app.models.config_creditos import ConfigCreditosSemestre


class CreditosRepository:

    def __init__(self, db: AsyncSession):
        self.db = db

    # ── Consultar config de un semestre específico ──────────────
    async def get_by_programa_semestre(
        self,
        programa_id: int,
        semestre: int,
    ) -> Optional[ConfigCreditosSemestre]:
        result = await self.db.execute(
            select(ConfigCreditosSemestre).where(
                ConfigCreditosSemestre.programa_id == programa_id,
                ConfigCreditosSemestre.semestre == semestre,
            )
        )
        return result.scalar_one_or_none()

    # ── Listar todas las configs de un programa ─────────────────
    async def list_by_programa(
        self,
        programa_id: int,
    ) -> list[ConfigCreditosSemestre]:
        result = await self.db.execute(
            select(ConfigCreditosSemestre)
            .where(ConfigCreditosSemestre.programa_id == programa_id)
            .order_by(ConfigCreditosSemestre.semestre)
        )
        return result.scalars().all()

    # ── Validar créditos de un semestre ─────────────────────────
    async def validar_creditos(
        self,
        programa_id: int,
        semestre: int,
        creditos: int,
    ) -> tuple[bool, str]:
        config = await self.get_by_programa_semestre(programa_id, semestre)
        if not config:
            return True, "Sin configuración de límites para este semestre"
        if creditos < config.creditos_minimos:
            return False, (
                f"Créditos ({creditos}) por debajo del mínimo "
                f"({config.creditos_minimos}) para semestre {semestre}"
            )
        if creditos > config.creditos_maximos:
            return False, (
                f"Créditos ({creditos}) supera el máximo "
                f"({config.creditos_maximos}) para semestre {semestre}"
            )
        return True, "Créditos dentro del rango permitido"