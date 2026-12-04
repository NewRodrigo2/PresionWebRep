from datetime import datetime, timezone

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Medico(Base):
    __tablename__ = "medicos"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    especialidad: Mapped[str | None] = mapped_column(String(120))
    cedula_profesional: Mapped[str | None] = mapped_column(String(60))
    telefono: Mapped[str | None] = mapped_column(String(50))
    fecha_registro: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class Asignacion(Base):
    __tablename__ = "asignaciones"
    __table_args__ = (
        UniqueConstraint("medico_id", "paciente_id", name="uq_asignacion_medico_paciente"),
        Index("uq_asignacion_principal_activa_paciente", "paciente_id", unique=True,
              postgresql_where=text("es_medico_principal IS TRUE AND activa IS TRUE")),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    medico_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("medicos.id"), nullable=False)
    paciente_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("pacientes.id"), nullable=False)
    es_medico_principal: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    activa: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    fecha_asignacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class ConfiguracionAlertas(Base):
    __tablename__ = "configuracion_alertas"
    __table_args__ = (
        CheckConstraint("sistolica_amarilla < sistolica_roja", name="ck_umbral_sistolica_orden"),
        CheckConstraint("diastolica_amarilla < diastolica_roja", name="ck_umbral_diastolica_orden"),
        CheckConstraint("sistolica_aislada_roja_desde >= 141", name="ck_umbral_sistolica_aislada"),
        CheckConstraint("pulso_rojo_menor_que BETWEEN 25 AND 150", name="ck_umbral_pulso_rango"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    paciente_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    sistolica_amarilla: Mapped[int] = mapped_column(Integer, default=130, nullable=False)
    sistolica_roja: Mapped[int] = mapped_column(Integer, default=140, nullable=False)
    diastolica_amarilla: Mapped[int] = mapped_column(Integer, default=85, nullable=False)
    diastolica_roja: Mapped[int] = mapped_column(Integer, default=90, nullable=False)
    sistolica_aislada_roja_desde: Mapped[int] = mapped_column(Integer, default=141, nullable=False)
    pulso_rojo_menor_que: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class TokenPaciente(Base):
    __tablename__ = "tokens_paciente"
    __table_args__ = (
        CheckConstraint("estado IN ('ACTIVO', 'REVOCADO', 'VENCIDO')", name="ck_token_paciente_estado"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    paciente_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    estado: Mapped[str] = mapped_column(String(20), default="ACTIVO", nullable=False)
    emitido_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    reactivado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revocado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    vence_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class SolicitudReactivacionToken(Base):
    __tablename__ = "solicitudes_reactivacion_token"
    __table_args__ = (
        CheckConstraint("estado IN ('PENDIENTE', 'RESUELTA')", name="ck_solicitud_token_estado"),
        Index(
            "uq_solicitud_token_pendiente_paciente",
            "paciente_id",
            unique=True,
            postgresql_where=text("estado = 'PENDIENTE'"),
        ),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    paciente_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=False
    )
    estado: Mapped[str] = mapped_column(String(20), default="PENDIENTE", nullable=False)
    solicitada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    resuelta_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resuelta_por: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="SET NULL")
    )
