from sqlalchemy import (
    BigInteger, String, ForeignKey,
    CheckConstraint, UniqueConstraint, TIMESTAMP, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.models.base import Base


class Prerequisito(Base):
    __tablename__ = "prg_prerequisitos"
    __table_args__ = (
        UniqueConstraint(
            "asignatura_id",
            "asignatura_prerequisito_id",
            name="uq_prerequisito_par",
        ),
        CheckConstraint(
            "tipo IN ('obligatorio', 'recomendado')",
            name="ck_tipo_prerequisito",
        ),
        CheckConstraint(
            "asignatura_id <> asignatura_prerequisito_id",
            name="ck_no_autoreferencia",
        ),
    )

    id:                          Mapped[int]      = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    asignatura_id:               Mapped[int]      = mapped_column(BigInteger, ForeignKey("prg_asignaturas.id"), nullable=False)
    asignatura_prerequisito_id:  Mapped[int]      = mapped_column(BigInteger, ForeignKey("prg_asignaturas.id"), nullable=False)
    tipo:                        Mapped[str]      = mapped_column(String(20), nullable=False)
    created_at:                  Mapped[datetime] = mapped_column(TIMESTAMP,  nullable=False, server_default=func.now())
    updated_at:                  Mapped[datetime] = mapped_column(TIMESTAMP,  nullable=False, server_default=func.now(), onupdate=func.now())

    # Relaciones
    asignatura: Mapped["Asignatura"] = relationship(
        "Asignatura",
        foreign_keys=[asignatura_id],
        back_populates="prerequisitos_requeridos",
    )
    asignatura_prerequisito: Mapped["Asignatura"] = relationship(
        "Asignatura",
        foreign_keys=[asignatura_prerequisito_id],
        back_populates="es_prerequisito_de",
    )

    def __repr__(self) -> str:
        return f"<Prerequisito asig={self.asignatura_id} requiere={self.asignatura_prerequisito_id} [{self.tipo}]>"