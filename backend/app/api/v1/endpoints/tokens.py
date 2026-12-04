from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user, require_recent_admin_auth, require_roles
from app.core.database import get_db
from app.models.paciente import Paciente
from app.models.seguimiento import SolicitudReactivacionToken, TokenPaciente
from app.models.usuario import RolUsuario, Usuario
from app.services.auditoria import registrar_evento
from app.services.tiempo import sumar_meses

patient_router = APIRouter(prefix="/paciente/me", tags=["Reactivación de token"])
admin_router = APIRouter(prefix="/admin", tags=["Reactivación de token"])


def _patient_for_user(db: Session, user: Usuario) -> Paciente:
    patient = db.scalar(select(Paciente).where(Paciente.usuario_id == user.id))
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    return patient


def _token_status(token: TokenPaciente | None) -> tuple[str, datetime | None]:
    if token is None:
        return "VENCIDO", None
    if token.estado == "ACTIVO" and token.vence_en <= datetime.now(timezone.utc):
        return "VENCIDO", token.vence_en
    return token.estado, token.vence_en


@patient_router.post("/solicitudes-reactivacion-token")
def solicitar_reactivacion(
    response: Response,
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> dict:
    patient = _patient_for_user(db, user)
    token = db.scalar(
        select(TokenPaciente)
        .where(TokenPaciente.paciente_id == patient.id)
        .with_for_update()
    )
    if token is None or token.estado != "REVOCADO":
        raise HTTPException(status_code=409, detail="TOKEN_NO_REVOCADO")
    pending = db.scalar(
        select(SolicitudReactivacionToken).where(
            SolicitudReactivacionToken.paciente_id == patient.id,
            SolicitudReactivacionToken.estado == "PENDIENTE",
        )
    )
    if pending:
        response.status_code = status.HTTP_200_OK
        registrar_evento(
            db,
            actor=user,
            paciente_id=patient.id,
            accion="SOLICITUD_REACTIVACION_REINTENTADA",
            recurso="solicitud_reactivacion_token",
            recurso_id=str(pending.id),
        )
        db.commit()
        return {"id": pending.id, "estado": pending.estado, "solicitada_en": pending.solicitada_en}
    request = SolicitudReactivacionToken(paciente_id=patient.id, estado="PENDIENTE")
    db.add(request)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="SOLICITUD_REACTIVACION_CREADA",
        recurso="solicitud_reactivacion_token",
        recurso_id=str(request.id),
    )
    db.commit()
    response.status_code = status.HTTP_201_CREATED
    return {"id": request.id, "estado": request.estado, "solicitada_en": request.solicitada_en}


@patient_router.get("/solicitudes-reactivacion-token/actual")
def estado_reactivacion_actual(
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> dict:
    patient = _patient_for_user(db, user)
    token = db.scalar(select(TokenPaciente).where(TokenPaciente.paciente_id == patient.id))
    request = db.scalar(
        select(SolicitudReactivacionToken)
        .where(SolicitudReactivacionToken.paciente_id == patient.id)
        .order_by(SolicitudReactivacionToken.solicitada_en.desc())
        .limit(1)
    )
    state, expires = _token_status(token)
    request_data = None
    if request:
        request_data = {
            "id": request.id,
            "estado": request.estado,
            "solicitada_en": request.solicitada_en,
            "resuelta_en": request.resuelta_en,
        }
    return {"solicitud": request_data, "estado_token": state, "vence_en": expires}


@admin_router.get("/solicitudes-token")
def listar_solicitudes_token(
    estado: Literal["pendiente", "resuelta", "todas"] = "pendiente",
    limit: int = 50,
    offset: int = 0,
    _: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> list[dict]:
    if limit < 1 or limit > 200 or offset < 0:
        raise HTTPException(status_code=422, detail="Paginación inválida.")
    statement = select(SolicitudReactivacionToken).order_by(
        SolicitudReactivacionToken.solicitada_en.desc()
    )
    if estado != "todas":
        statement = statement.where(SolicitudReactivacionToken.estado == estado.upper())
    requests = db.scalars(statement.offset(offset).limit(limit)).all()
    results = []
    for request in requests:
        patient = db.get(Paciente, request.paciente_id)
        user = db.get(Usuario, patient.usuario_id) if patient else None
        token = db.scalar(select(TokenPaciente).where(TokenPaciente.paciente_id == request.paciente_id))
        token_state, expires = _token_status(token)
        results.append(
            {
                "id": request.id,
                "paciente_id": request.paciente_id,
                "nombre_completo": user.nombre_completo if user else None,
                "solicitada_en": request.solicitada_en,
                "estado": request.estado,
                "estado_token": token_state,
                "vence_en": expires,
            }
        )
    return results


@admin_router.post("/solicitudes-token/{solicitud_id}/reactivar")
def reactivar_token(
    solicitud_id: int,
    admin: Usuario = Depends(require_recent_admin_auth),
    db: Session = Depends(get_db),
) -> dict:
    request = db.scalar(
        select(SolicitudReactivacionToken)
        .where(SolicitudReactivacionToken.id == solicitud_id)
        .with_for_update()
    )
    if request is None:
        raise HTTPException(status_code=404, detail="Solicitud no encontrada.")
    if request.estado != "PENDIENTE":
        raise HTTPException(status_code=409, detail="SOLICITUD_NO_PENDIENTE")
    token = db.scalar(
        select(TokenPaciente)
        .where(TokenPaciente.paciente_id == request.paciente_id)
        .with_for_update()
    )
    if token is None or token.estado != "REVOCADO":
        raise HTTPException(status_code=409, detail="TOKEN_NO_REVOCADO")
    now = datetime.now(timezone.utc)
    previous_expiry = token.vence_en
    token.estado = "ACTIVO"
    token.reactivado_en = now
    token.revocado_en = None
    token.vence_en = sumar_meses(now, 12)
    request.estado = "RESUELTA"
    request.resuelta_en = now
    request.resuelta_por = admin.id
    db.flush()
    registrar_evento(
        db,
        actor=admin,
        paciente_id=request.paciente_id,
        solicitud_token_id=request.id,
        accion="TOKEN_REACTIVADO",
        recurso="solicitud_reactivacion_token",
        recurso_id=str(request.id),
        metadatos={
            "token_id": str(token.id),
            "vence_anterior": previous_expiry.isoformat(),
            "vence_nuevo": token.vence_en.isoformat(),
        },
    )
    db.commit()
    return {
        "id": request.id,
        "estado": request.estado,
        "token_estado": token.estado,
        "reactivado_en": now,
        "vence_en": token.vence_en,
    }
