import enum
import uuid
from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, Enum, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class EstadoSemaforo(str, enum.Enum):
    VERDE = "VERDE"
    AMARILLO = "AMARILLO"
    ROJO = "ROJO"
    SIN_CLASIFICAR = "SIN_CLASIFICAR"


class Lectura(Base):
    __tablename__ = "lecturas"
    __table_args__ = (
        CheckConstraint("sistolica > 0 AND sistolica <= 350", name="ck_lectura_sistolica_rango"),
        CheckConstraint("diastolica > 0 AND diastolica <= 250", name="ck_lectura_diastolica_rango"),
        CheckConstraint("pulso > 0 AND pulso <= 300", name="ck_lectura_pulso_rango"),
        Index("ix_lecturas_paciente_tomada_en", "paciente_id", "tomada_en"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    paciente_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("pacientes.id", ondelete="CASCADE"),
        nullable=False,
    )
    sistolica: Mapped[int] = mapped_column(Integer, nullable=False)
    diastolica: Mapped[int] = mapped_column(Integer, nullable=False)
    pulso: Mapped[int] = mapped_column(Integer, nullable=False)
    estado_semaforo: Mapped[EstadoSemaforo] = mapped_column(
        Enum(EstadoSemaforo, name="estado_semaforo_enum"),
        default=EstadoSemaforo.SIN_CLASIFICAR,
        nullable=False,
    )
    notas: Mapped[str | None] = mapped_column(String(300), nullable=True)
    tomada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    registrada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )