from sqlalchemy import (
    BigInteger, String, Text, Integer,
    CheckConstraint, TIMESTAMP, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.models.base import Base


class Programa(Base):
    __tablename__ = "prg_programas"
    __table_args__ = (
        CheckConstraint("duracion_semestres > 0", name="ck_duracion_positiva"),
        CheckConstraint("total_creditos > 0",     name="ck_creditos_positivos"),
        CheckConstraint(
            "estado IN ('activo', 'inactivo', 'en_revision')",
            name="ck_estado_programa",
        ),
    )

    id:                   Mapped[int]           = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    codigo:               Mapped[str]           = mapped_column(String(20),  unique=True, nullable=False)
    nombre:               Mapped[str]           = mapped_column(String(200), nullable=False)
    descripcion:          Mapped[str | None]    = mapped_column(Text,        nullable=True)
    duracion_semestres:   Mapped[int]           = mapped_column(Integer,     nullable=False)
    total_creditos:       Mapped[int]           = mapped_column(Integer,     nullable=False)
    estado:               Mapped[str]           = mapped_column(String(20),  nullable=False, default="activo")
    coordinador_usuario_id: Mapped[int | None]  = mapped_column(BigInteger,  nullable=True)
    created_at:           Mapped[datetime]      = mapped_column(TIMESTAMP,   nullable=False, server_default=func.now())
    updated_at:           Mapped[datetime]      = mapped_column(TIMESTAMP,   nullable=False, server_default=func.now(), onupdate=func.now())

    # Relaciones
    asignaturas:          Mapped[list["Asignatura"]]          = relationship("Asignatura",        back_populates="programa",  cascade="all, delete-orphan")
    versiones_malla:      Mapped[list["VersionMalla"]]        = relationship("VersionMalla",       back_populates="programa",  cascade="all, delete-orphan")
    config_creditos:      Mapped[list["ConfigCreditosSemestre"]] = relationship("ConfigCreditosSemestre", back_populates="programa", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Programa {self.codigo} — {self.nombre}>"