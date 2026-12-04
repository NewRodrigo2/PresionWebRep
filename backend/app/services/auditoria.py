import uuid

from sqlalchemy.orm import Session

from app.models.seguridad import AuditLog
from app.models.usuario import Usuario


def registrar_evento(
    db: Session,
    *,
    actor: Usuario | None,
    accion: str,
    recurso: str,
    recurso_id: str | None = None,
    paciente_id: int | None = None,
    solicitud_token_id: int | None = None,
    resultado: str = "EXITOSO",
    codigo_resultado: str | None = None,
    metadatos: dict | None = None,
    correlation_id: uuid.UUID | None = None,
) -> None:
    """Guarda solo metadatos operativos, nunca cifras clínicas ni secretos."""
    db.add(
        AuditLog(
            usuario_id=actor.id if actor else None,
            rol_actor=actor.rol.value if actor else None,
            paciente_id=paciente_id,
            accion=accion,
            recurso_tipo=recurso,
            recurso_id=recurso_id,
            solicitud_token_id=solicitud_token_id,
            metadatos=metadatos or {},
            resultado=resultado,
            codigo_resultado=codigo_resultado,
            correlation_id=correlation_id or uuid.uuid4(),
        )
    )
