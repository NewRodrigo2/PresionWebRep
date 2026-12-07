from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.auth.dependencies import bearer_scheme, require_roles
from app.auth.security import create_access_token, decode_access_token, hash_password, verify_password
from app.core.database import get_db
from app.models.paciente import Paciente
from app.models.seguimiento import Medico
from app.models.seguridad import SesionRevocada
from app.models.usuario import RolUsuario, Usuario
from app.schemas.auth import (
    CambioPasswordRequest,
    LoginRequest,
    ReautenticacionRequest,
    TokenResponse,
)
from app.services.auditoria import registrar_evento
from app.services.rate_limit import clear_rate_limit, enforce_rate_limit

router = APIRouter(prefix="/auth", tags=["Autenticación"])
patient_auth_router = APIRouter(prefix="/paciente/auth/passkey", tags=["Autenticación paciente"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    normalized_email = payload.email.lower()
    enforce_rate_limit(db, request, scope="auth.login.ip", subject="all", capacity=20, refill_seconds=15)
    enforce_rate_limit(db, request, scope="auth.login.account", subject=normalized_email, capacity=5, refill_seconds=180)
    user = db.scalar(select(Usuario).where(func.lower(Usuario.correo) == normalized_email))
    valid_role = user is not None and user.rol in (RolUsuario.MEDICO, RolUsuario.ADMIN)
    valid_password = bool(
        valid_role
        and user.activo
        and user.password_hash
        and verify_password(payload.password, user.password_hash)
    )
    if not valid_password:
        registrar_evento(
            db,
            actor=user if user and user.activo else None,
            accion="INICIO_SESION",
            recurso="usuario",
            resultado="RECHAZADO",
            codigo_resultado="CREDENCIALES_INVALIDAS",
        )
        db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas.")

    registrar_evento(
        db, actor=user, accion="INICIO_SESION", recurso="usuario", recurso_id=str(user.id)
    )
    db.commit()
    clear_rate_limit(db, request, scope="auth.login.account", subject=normalized_email)
    token = create_access_token(str(user.id), user.rol.value)
    return TokenResponse(access_token=token, rol=user.rol.value, nombre_completo=user.nombre_completo)


@router.get("/me")
def obtener_sesion(
    user: Usuario = Depends(get_current_user), db: Session = Depends(get_db)
) -> dict:
    result = {
        "usuario_id": user.id,
        "rol": user.rol.value,
        "nombre_completo": user.nombre_completo,
    }
    if user.rol == RolUsuario.PACIENTE:
        patient = db.scalar(select(Paciente).where(Paciente.usuario_id == user.id))
        result["paciente_id"] = patient.id if patient else None
    elif user.rol == RolUsuario.MEDICO:
        physician = db.scalar(select(Medico).where(Medico.usuario_id == user.id))
        result["medico_id"] = physician.id if physician else None
    return result


@router.post("/change-password")
def cambiar_contrasena(
    payload: CambioPasswordRequest,
    user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    if user.rol == RolUsuario.PACIENTE:
        raise HTTPException(status_code=403, detail="El paciente accede mediante passkey.")
    if not user.password_hash or not verify_password(payload.password_actual, user.password_hash):
        registrar_evento(
            db,
            actor=user,
            accion="CAMBIO_CONTRASENA",
            recurso="usuario",
            recurso_id=str(user.id),
            resultado="RECHAZADO",
            codigo_resultado="CONTRASENA_ACTUAL_INVALIDA",
        )
        db.commit()
        raise HTTPException(status_code=400, detail="La contraseña actual no es correcta.")
    user.password_hash = hash_password(payload.password_nueva)
    registrar_evento(
        db, actor=user, accion="CAMBIO_CONTRASENA", recurso="usuario", recurso_id=str(user.id)
    )
    db.commit()
    return {"mensaje": "Contraseña actualizada."}


@router.post("/step-up", response_model=TokenResponse)
def reautenticar_admin(
    payload: ReautenticacionRequest,
    request: Request,
    user: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> TokenResponse:
    subject = f"admin:{user.id}"
    enforce_rate_limit(db, request, scope="auth.step-up.ip", subject="all", capacity=20, refill_seconds=15)
    enforce_rate_limit(db, request, scope="auth.step-up.account", subject=subject, capacity=5, refill_seconds=180)
    if not user.password_hash or not verify_password(payload.password_actual, user.password_hash):
        registrar_evento(
            db,
            actor=user,
            accion="REAUTENTICACION_ADMIN",
            recurso="usuario",
            recurso_id=str(user.id),
            resultado="RECHAZADO",
            codigo_resultado="CREDENCIAL_INVALIDA",
        )
        db.commit()
        raise HTTPException(status_code=401, detail="No se pudo reautenticar la cuenta.")
    now = datetime.now(timezone.utc)
    registrar_evento(
        db, actor=user, accion="REAUTENTICACION_ADMIN", recurso="usuario", recurso_id=str(user.id)
    )
    db.commit()
    clear_rate_limit(db, request, scope="auth.step-up.account", subject=subject)
    token = create_access_token(str(user.id), user.rol.value, expires_minutes=5, reauth_at=now)
    return TokenResponse(access_token=token, rol=user.rol.value, nombre_completo=user.nombre_completo)


@patient_auth_router.post("/cerrar-sesion", status_code=status.HTTP_204_NO_CONTENT)
def cerrar_sesion_paciente(
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Response:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Sesión inválida.")
    try:
        claims = decode_access_token(credentials.credentials)
        expiration = datetime.fromtimestamp(int(claims["exp"]), tz=timezone.utc)
        jti = str(claims["jti"])
    except (jwt.PyJWTError, KeyError, TypeError, ValueError):
        raise HTTPException(status_code=401, detail="Sesión inválida.") from None
    db.add(SesionRevocada(jti=jti, vence_en=expiration))
    registrar_evento(db, actor=user, accion="CIERRE_SESION", recurso="sesion", recurso_id=jti)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
