import enum
from datetime import datetime, timezone

from sqlalchemy import BigInteger, CheckConstraint, DateTime, Enum, ForeignKey, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, synonym

from app.core.database import Base


class EstadoSemaforo(str, enum.Enum):
    VERDE = "VERDE"
    AMARILLO = "AMARILLO"
    ROJO = "ROJO"
    SIN_CLASIFICAR = "SIN_CLASIFICAR"


class Lectura(Base):
    __tablename__ = "lecturas"
    __table_args__ = (
        CheckConstraint("sistolica BETWEEN 80 AND 300", name="ck_lectura_sistolica_rango"),
        CheckConstraint("diastolica BETWEEN 40 AND 200", name="ck_lectura_diastolica_rango"),
        CheckConstraint("pulso BETWEEN 30 AND 250", name="ck_lectura_pulso_rango"),
        CheckConstraint("sistolica > diastolica", name="ck_lectura_presion_coherente"),
        Index("ix_lecturas_paciente_fecha_hora", "paciente_id", "fecha_hora"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    paciente_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False
    )
    sistolica: Mapped[int] = mapped_column(Integer, nullable=False)
    diastolica: Mapped[int] = mapped_column(Integer, nullable=False)
    pulso: Mapped[int] = mapped_column(Integer, nullable=False)
    estado: Mapped[EstadoSemaforo] = mapped_column(
        Enum(EstadoSemaforo, name="estado_lectura_enum"),
        default=EstadoSemaforo.SIN_CLASIFICAR,
        nullable=False,
    )
    comentarios: Mapped[str | None] = mapped_column(String(500), nullable=True)
    origen: Mapped[str] = mapped_column(String(30), default="PWA_MANUAL", nullable=False)
    zona_horaria_registro: Mapped[str] = mapped_column(String(64), nullable=False)
    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Aliases transitorios para las tablas/código locales anteriores a DOC-400.
    estado_semaforo = synonym("estado")
    notas = synonym("comentarios")
    tomada_en = synonym("fecha_hora")
    registrada_en = synonym("creado_en")
