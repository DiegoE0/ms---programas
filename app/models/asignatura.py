from sqlalchemy import (
    BigInteger, String, Text, Integer,
    ForeignKey, CheckConstraint, TIMESTAMP, func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from app.models.base import Base


class Asignatura(Base):
    __tablename__ = "prg_asignaturas"
    __table_args__ = (
        CheckConstraint("creditos > 0",                           name="ck_creditos_asignatura"),
        CheckConstraint("horas_semanales > 0",                    name="ck_horas_positivas"),
        CheckConstraint("semestre_sugerido BETWEEN 1 AND 20",     name="ck_semestre_rango"),
        CheckConstraint(
            "tipo IN ('teorica', 'practica', 'teorico_practica')",
            name="ck_tipo_asignatura",
        ),
        CheckConstraint(
            "estado IN ('activo', 'inactivo')",
            name="ck_estado_asignatura",
        ),
    )

    id:                Mapped[int]        = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    codigo:            Mapped[str]        = mapped_column(String(20),  unique=True,  nullable=False)
    nombre:            Mapped[str]        = mapped_column(String(200), nullable=False)
    descripcion:       Mapped[str | None] = mapped_column(Text,        nullable=True)
    creditos:          Mapped[int]        = mapped_column(Integer,     nullable=False)
    semestre_sugerido: Mapped[int]        = mapped_column(Integer,     nullable=False)
    programa_id:       Mapped[int]        = mapped_column(BigInteger,  ForeignKey("prg_programas.id"), nullable=False)
    horas_semanales:   Mapped[int]        = mapped_column(Integer,     nullable=False)
    tipo:              Mapped[str]        = mapped_column(String(30),  nullable=False)
    estado:            Mapped[str]        = mapped_column(String(20),  nullable=False, default="activo")
    created_at:        Mapped[datetime]   = mapped_column(TIMESTAMP,   nullable=False, server_default=func.now())
    updated_at:        Mapped[datetime]   = mapped_column(TIMESTAMP,   nullable=False, server_default=func.now(), onupdate=func.now())

    # Relaciones
    programa: Mapped["Programa"] = relationship("Programa", back_populates="asignaturas")

    prerequisitos_requeridos: Mapped[list["Prerequisito"]] = relationship(
        "Prerequisito",
        foreign_keys="Prerequisito.asignatura_id",
        back_populates="asignatura",
        cascade="all, delete-orphan",
    )
    es_prerequisito_de: Mapped[list["Prerequisito"]] = relationship(
        "Prerequisito",
        foreign_keys="Prerequisito.asignatura_prerequisito_id",
        back_populates="asignatura_prerequisito",
    )

    def __repr__(self) -> str:
        return f"<Asignatura {self.codigo} — {self.nombre}>"