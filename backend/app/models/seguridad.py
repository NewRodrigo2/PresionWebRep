import uuid
from datetime import datetime, timezone

from sqlalchemy import BigInteger, Boolean, CheckConstraint, DateTime, Float, ForeignKey, Integer, LargeBinary, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CredencialPasskey(Base):
    __tablename__ = "credenciales_passkey"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="CASCADE"), nullable=False, index=True
    )
    credential_id: Mapped[bytes] = mapped_column(LargeBinary, unique=True, nullable=False)
    clave_publica: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    contador_firmas: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    nombre_dispositivo: Mapped[str | None] = mapped_column(String(120))
    revocada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    creada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    ultimo_uso_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class ActivacionPasskey(Base):
    __tablename__ = "activaciones_passkey"
    __table_args__ = (
        CheckConstraint("proposito IN ('ALTA', 'RECUPERACION')", name="ck_activacion_passkey_proposito"),
        CheckConstraint("vence_en > creada_en", name="ck_activacion_passkey_vigencia"),
        CheckConstraint(
            "(proposito = 'ALTA' AND paciente_id IS NULL) OR "
            "(proposito = 'RECUPERACION' AND paciente_id IS NOT NULL)",
            name="ck_activacion_passkey_paciente",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    paciente_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="CASCADE"), nullable=True, index=True
    )
    codigo_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    proposito: Mapped[str] = mapped_column(String(20), nullable=False)
    iniciada_por: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("usuarios.id"), nullable=False
    )
    vence_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    creada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    consumida_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class WebAuthnChallenge(Base):
    __tablename__ = "webauthn_challenges"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    challenge: Mapped[bytes] = mapped_column(LargeBinary, nullable=False)
    proposito: Mapped[str] = mapped_column(String(20), nullable=False)
    activacion_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("activaciones_passkey.id", ondelete="CASCADE")
    )
    user_handle: Mapped[bytes | None] = mapped_column(LargeBinary)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    consumido_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    usuario_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("usuarios.id", ondelete="SET NULL"), nullable=True, index=True
    )
    rol_actor: Mapped[str | None] = mapped_column(String(20), nullable=True)
    paciente_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("pacientes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    solicitud_token_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("solicitudes_reactivacion_token.id", ondelete="SET NULL"), nullable=True
    )
    accion: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    recurso_tipo: Mapped[str | None] = mapped_column(String(60), nullable=True)
    recurso_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    metadatos: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    resultado: Mapped[str] = mapped_column(String(30), default="EXITOSO", nullable=False)
    codigo_resultado: Mapped[str | None] = mapped_column(String(80), nullable=True)
    correlation_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True, index=True)
    ip_origen: Mapped[str | None] = mapped_column(String(64), nullable=True)
    fecha_hora: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )


class SesionRevocada(Base):
    __tablename__ = "sesiones_revocadas"

    jti: Mapped[str] = mapped_column(String(36), primary_key=True)
    vence_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    revocada_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )


class RateLimitBucket(Base):
    __tablename__ = "rate_limit_buckets"

    key_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    tokens_disponibles: Mapped[float] = mapped_column(Float, nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )
