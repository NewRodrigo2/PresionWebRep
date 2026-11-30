import uuid
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Paciente(Base):
    __tablename__ = "pacientes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("usuarios.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    consentimiento_expreso: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )
    consentimiento_fecha: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Umbrales personalizados opcionales (si no están definidos, se usará "SIN CLASIFICAR" o regla base)
    sistolica_alta: Mapped[int | None] = mapped_column(Integer, nullable=True)
    diastolica_alta: Mapped[int | None] = mapped_column(Integer, nullable=True)
    pulso_bajo: Mapped[int | None] = mapped_column(Integer, default=50, nullable=True)

    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )