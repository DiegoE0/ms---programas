from sqlalchemy import (
    BigInteger, Integer, ForeignKey,
    CheckConstraint, UniqueConstraint, TIMESTAMP, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.models.base import Base


class ConfigCreditosSemestre(Base):
    __tablename__ = "prg_config_creditos_semestre"
    __table_args__ = (
        UniqueConstraint("programa_id", "semestre", name="uq_config_programa_semestre"),
        CheckConstraint("semestre BETWEEN 1 AND 20",             name="ck_semestre_config"),
        CheckConstraint("creditos_minimos > 0",                  name="ck_creditos_min"),
        CheckConstraint("creditos_maximos > creditos_minimos",   name="ck_creditos_rango"),
    )

    id:               Mapped[int]      = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    programa_id:      Mapped[int]      = mapped_column(BigInteger, ForeignKey("prg_programas.id"), nullable=False)
    semestre:         Mapped[int]      = mapped_column(Integer,    nullable=False)
    creditos_minimos: Mapped[int]      = mapped_column(Integer,    nullable=False)
    creditos_maximos: Mapped[int]      = mapped_column(Integer,    nullable=False)
    created_at:       Mapped[datetime] = mapped_column(TIMESTAMP,  nullable=False, server_default=func.now())
    updated_at:       Mapped[datetime] = mapped_column(TIMESTAMP,  nullable=False, server_default=func.now(), onupdate=func.now())

    # Relación
    programa: Mapped["Programa"] = relationship("Programa", back_populates="config_creditos")

    def __repr__(self) -> str:
        return f"<ConfigCreditos programa={self.programa_id} semestre={self.semestre} [{self.creditos_minimos}-{self.creditos_maximos}]>"