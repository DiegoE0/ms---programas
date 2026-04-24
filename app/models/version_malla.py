from sqlalchemy import (
    BigInteger, String, Text, Date,
    ForeignKey, CheckConstraint, TIMESTAMP, func, Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date
from app.models.base import Base


class VersionMalla(Base):
    __tablename__ = "prg_versiones_malla"
    __table_args__ = (
        CheckConstraint(
            "estado IN ('vigente', 'historica', 'borrador')",
            name="ck_estado_version",
        ),
        # Índice único parcial: solo una versión 'vigente' por programa
        Index(
            "ix_uq_version_vigente_por_programa",
            "programa_id",
            unique=True,
            postgresql_where="estado = 'vigente'",
        ),
    )

    id:                    Mapped[int]        = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    programa_id:           Mapped[int]        = mapped_column(BigInteger, ForeignKey("prg_programas.id"), nullable=False)
    version_id:            Mapped[str]        = mapped_column(String(20), nullable=False)
    fecha_vigencia_inicio: Mapped[date]       = mapped_column(Date,       nullable=False)
    fecha_vigencia_fin:    Mapped[date | None] = mapped_column(Date,      nullable=True)
    estado:                Mapped[str]        = mapped_column(String(20), nullable=False, default="borrador")
    descripcion_cambios:   Mapped[str | None] = mapped_column(Text,       nullable=True)
    creado_por_usuario_id: Mapped[int]        = mapped_column(BigInteger, nullable=False)
    created_at:            Mapped[datetime]   = mapped_column(TIMESTAMP,  nullable=False, server_default=func.now())

    # Relación
    programa: Mapped["Programa"] = relationship("Programa", back_populates="versiones_malla")

    def __repr__(self) -> str:
        return f"<VersionMalla {self.version_id} programa={self.programa_id} [{self.estado}]>"