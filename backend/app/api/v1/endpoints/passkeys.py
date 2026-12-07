import json
import secrets
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from webauthn import (
    base64url_to_bytes,
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers.exceptions import InvalidAuthenticationResponse, InvalidRegistrationResponse
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from app.auth.dependencies import require_roles
from app.auth.security import create_access_token, hash_password, verify_password
from app.core.config import settings
from app.core.database import get_db
from app.models.paciente import Paciente
from app.models.seguridad import ActivacionPasskey, CredencialPasskey, WebAuthnChallenge
from app.models.seguimiento import ConfiguracionAlertas, Medico
from app.models.usuario import RolUsuario, Usuario
from app.schemas.passkeys import (
    CompletarActivacionPasskey,
    RespuestaWebAuthn,
    SolicitarOpcionesActivacion,
)
from app.services.auditoria import registrar_evento
from app.services.rate_limit import clear_rate_limit, enforce_rate_limit

activation_router = APIRouter(tags=["Activación de passkey"])
patient_router = APIRouter(prefix="/paciente", tags=["Autenticación paciente"])


def _require_activation_operator(db: Session, user: Usuario) -> None:
    if user.rol == RolUsuario.MEDICO and db.scalar(
        select(Medico.id).where(Medico.usuario_id == user.id)
    ) is None:
        raise HTTPException(status_code=403, detail="La cuenta médica no tiene perfil activo.")


def _activation(db: Session, code: str, *, lock: bool = False) -> ActivacionPasskey | None:
    now = datetime.now(timezone.utc)
    statement = select(ActivacionPasskey).where(
        ActivacionPasskey.consumida_en.is_(None), ActivacionPasskey.vence_en > now
    )
    if lock:
        statement = statement.with_for_update()
    candidates = db.scalars(statement).all()
    return next((item for item in candidates if verify_password(code, item.codigo_hash)), None)


@activation_router.post("/medico/activaciones-paciente", status_code=status.HTTP_201_CREATED)
def iniciar_alta_passkey(
    request: Request,
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO, RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    _require_activation_operator(db, user)
    enforce_rate_limit(
        db, request, scope="passkey.issue.operator", subject=str(user.id),
        capacity=30, refill_seconds=120,
    )
    code = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    activation = ActivacionPasskey(
        codigo_hash=hash_password(code),
        proposito="ALTA",
        iniciada_por=user.id,
        creada_en=now,
        vence_en=now + timedelta(minutes=10),
    )
    db.add(activation)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        accion="ACTIVACION_PASSKEY_INICIADA",
        recurso="activacion_passkey",
        recurso_id=str(activation.id),
        metadatos={"proposito": "ALTA"},
    )
    db.commit()
    return {"activacion_id": activation.id, "codigo": code, "vence_en": activation.vence_en}


@activation_router.post("/medico/pacientes/{paciente_id}/activaciones-passkey", status_code=201)
def iniciar_recuperacion_passkey(
    paciente_id: int,
    request: Request,
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO, RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    _require_activation_operator(db, user)
    enforce_rate_limit(
        db, request, scope="passkey.issue.operator", subject=str(user.id),
        capacity=30, refill_seconds=120,
    )
    enforce_rate_limit(
        db, request, scope="passkey.recovery.patient", subject=str(paciente_id),
        capacity=3, refill_seconds=28_800,
    )
    patient = db.get(Paciente, paciente_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    code = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    activation = ActivacionPasskey(
        paciente_id=patient.id,
        codigo_hash=hash_password(code),
        proposito="RECUPERACION",
        iniciada_por=user.id,
        creada_en=now,
        vence_en=now + timedelta(minutes=10),
    )
    db.add(activation)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="RECUPERACION_PASSKEY_INICIADA",
        recurso="activacion_passkey",
        recurso_id=str(activation.id),
    )
    db.commit()
    return {"activacion_id": activation.id, "codigo": code, "vence_en": activation.vence_en}


@patient_router.post("/activaciones-passkey/opciones")
def opciones_alta_passkey(
    payload: SolicitarOpcionesActivacion,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    enforce_rate_limit(
        db, request, scope="passkey.activation-options.ip", subject="all",
        capacity=10, refill_seconds=30,
    )
    activation = _activation(db, payload.codigo)
    if activation is None:
        raise HTTPException(status_code=400, detail="La activación no es válida o venció.")
    enforce_rate_limit(
        db, request, scope="passkey.activation-options.code", subject=str(activation.id),
        capacity=10, refill_seconds=60,
    )
    handle = uuid.uuid4().bytes
    existing_credentials = []
    if activation.paciente_id:
        patient = db.get(Paciente, activation.paciente_id)
        user_id = patient.usuario_id if patient else None
        if user_id:
            handle = uuid.uuid4().bytes
            existing_credentials = db.scalars(
                select(CredencialPasskey).where(
                    CredencialPasskey.usuario_id == user_id,
                    CredencialPasskey.revocada_en.is_(None),
                )
            ).all()
    options = generate_registration_options(
        rp_id=settings.webauthn_rp_id,
        rp_name=settings.app_name,
        user_id=handle,
        user_name=f"paciente-{uuid.UUID(bytes=handle)}",
        user_display_name="Paciente PresionWeb",
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.REQUIRED,
            user_verification=UserVerificationRequirement.REQUIRED,
        ),
        exclude_credentials=[
            PublicKeyCredentialDescriptor(id=credential.credential_id)
            for credential in existing_credentials
        ],
    )
    now = datetime.now(timezone.utc)
    challenge = WebAuthnChallenge(
        challenge=options.challenge,
        proposito="REGISTRO",
        activacion_id=activation.id,
        user_handle=handle,
        expira_en=now + timedelta(minutes=5),
    )
    db.add(challenge)
    db.commit()
    return {
        "challenge_id": challenge.id,
        "proposito": activation.proposito,
        "publicKey": json.loads(options_to_json(options)),
    }


@patient_router.post("/activaciones-passkey/completar")
def completar_activacion_passkey(
    payload: CompletarActivacionPasskey,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    enforce_rate_limit(
        db, request, scope="passkey.activation-complete.ip", subject="all",
        capacity=10, refill_seconds=30,
    )
    enforce_rate_limit(
        db, request, scope="passkey.activation-complete.code", subject=payload.codigo,
        capacity=5, refill_seconds=120,
    )
    activation = _activation(db, payload.codigo, lock=True)
    if activation is None:
        raise HTTPException(status_code=400, detail="La activación no es válida o venció.")
    now = datetime.now(timezone.utc)
    challenge = db.scalar(
        select(WebAuthnChallenge)
        .where(
            WebAuthnChallenge.id == payload.challenge_id,
            WebAuthnChallenge.activacion_id == activation.id,
            WebAuthnChallenge.proposito == "REGISTRO",
            WebAuthnChallenge.consumido_en.is_(None),
            WebAuthnChallenge.expira_en > now,
        )
        .with_for_update()
    )
    if challenge is None:
        raise HTTPException(status_code=400, detail="El desafío WebAuthn no es válido o venció.")
    try:
        verified = verify_registration_response(
            credential=payload.credential,
            expected_challenge=challenge.challenge,
            expected_rp_id=settings.webauthn_rp_id,
            expected_origin=settings.webauthn_origin,
            require_user_verification=True,
        )
    except (InvalidRegistrationResponse, ValueError, TypeError):
        challenge.consumido_en = now
        registrar_evento(
            db,
            actor=None,
            paciente_id=activation.paciente_id,
            accion="REGISTRO_PASSKEY_RECHAZADO",
            recurso="activacion_passkey",
            recurso_id=str(activation.id),
            resultado="RECHAZADO",
            codigo_resultado="PRUEBA_INVALIDA",
        )
        db.commit()
        raise HTTPException(status_code=401, detail="No se pudo verificar la passkey.") from None

    if activation.proposito == "ALTA":
        if not payload.nombre or not payload.apellidos:
            raise HTTPException(status_code=422, detail="Se requieren nombre y apellidos para el alta.")
        correo = str(payload.correo).lower() if payload.correo else None
        if correo and db.scalar(select(Usuario.id).where(func.lower(Usuario.correo) == correo)):
            raise HTTPException(status_code=409, detail="El correo ya está registrado.")
        user = Usuario(
            rol=RolUsuario.PACIENTE,
            nombre=payload.nombre,
            apellidos=payload.apellidos,
            correo=correo,
            password_hash=None,
            activo=True,
        )
        db.add(user)
        db.flush()
        patient = Paciente(
            usuario_id=user.id,
            fecha_nacimiento=payload.fecha_nacimiento,
            sexo=payload.sexo,
            telefono=payload.telefono,
            consentimiento_expreso=False,
        )
        db.add(patient)
        db.flush()
        db.add(ConfiguracionAlertas(paciente_id=patient.id))
        activation.paciente_id = patient.id
        response.status_code = status.HTTP_201_CREATED
        audit_action = "ALTA_PASSKEY_COMPLETADA"
    else:
        patient = db.get(Paciente, activation.paciente_id)
        if patient is None:
            raise HTTPException(status_code=404, detail="Paciente no encontrado.")
        user = db.get(Usuario, patient.usuario_id)
        if user is None or user.rol != RolUsuario.PACIENTE:
            raise HTTPException(status_code=409, detail="La cuenta de paciente no está disponible.")
        for old_credential in db.scalars(
            select(CredencialPasskey).where(
                CredencialPasskey.usuario_id == user.id,
                CredencialPasskey.revocada_en.is_(None),
            )
        ):
            old_credential.revocada_en = now
        audit_action = "RECUPERACION_PASSKEY_COMPLETADA"

    duplicate = db.scalar(
        select(CredencialPasskey.id).where(CredencialPasskey.credential_id == verified.credential_id)
    )
    if duplicate:
        challenge_id = challenge.id
        db.rollback()
        failed_challenge = db.get(WebAuthnChallenge, challenge_id)
        if failed_challenge:
            failed_challenge.consumido_en = now
        db.commit()
        raise HTTPException(status_code=409, detail="La passkey ya está registrada.")
    db.add(
        CredencialPasskey(
            usuario_id=user.id,
            credential_id=verified.credential_id,
            clave_publica=verified.credential_public_key,
            contador_firmas=verified.sign_count,
        )
    )
    activation.consumida_en = now
    challenge.consumido_en = now
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion=audit_action,
        recurso="credencial_passkey",
        metadatos={"credencial_id": "registrada"},
    )
    db.commit()
    return {
        "access_token": create_access_token(str(user.id), user.rol.value),
        "token_type": "bearer",
        "rol": user.rol.value,
        "nombre_completo": user.nombre_completo,
        "paciente_id": patient.id,
    }


@patient_router.post("/auth/passkey/opciones")
def opciones_autenticacion_passkey(
    request: Request, db: Session = Depends(get_db)
) -> dict:
    enforce_rate_limit(
        db, request, scope="passkey.login-options.ip", subject="all",
        capacity=10, refill_seconds=30,
    )
    options = generate_authentication_options(
        rp_id=settings.webauthn_rp_id,
        user_verification=UserVerificationRequirement.REQUIRED,
    )
    challenge = WebAuthnChallenge(
        challenge=options.challenge,
        proposito="AUTENTICACION",
        expira_en=datetime.now(timezone.utc) + timedelta(minutes=5),
    )
    db.add(challenge)
    db.commit()
    return {"challenge_id": challenge.id, "publicKey": json.loads(options_to_json(options))}


@patient_router.post("/auth/passkey/verificar")
def verificar_passkey(
    payload: RespuestaWebAuthn,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    enforce_rate_limit(
        db, request, scope="passkey.login-verify.ip", subject="all",
        capacity=20, refill_seconds=15,
    )
    now = datetime.now(timezone.utc)
    challenge = db.scalar(
        select(WebAuthnChallenge)
        .where(
            WebAuthnChallenge.id == payload.challenge_id,
            WebAuthnChallenge.proposito == "AUTENTICACION",
            WebAuthnChallenge.consumido_en.is_(None),
            WebAuthnChallenge.expira_en > now,
        )
        .with_for_update()
    )
    if challenge is None:
        raise HTTPException(status_code=401, detail="El desafío WebAuthn no es válido o venció.")
    try:
        raw_id = base64url_to_bytes(payload.credential.get("rawId") or payload.credential.get("id", ""))
    except Exception:
        challenge.consumido_en = now
        db.commit()
        raise HTTPException(status_code=401, detail="La passkey no pudo verificarse.") from None
    credential_subject = raw_id.hex()
    enforce_rate_limit(
        db, request, scope="passkey.login-verify.credential", subject=credential_subject,
        capacity=5, refill_seconds=180,
    )
    credential = db.scalar(
        select(CredencialPasskey).where(
            CredencialPasskey.credential_id == raw_id,
            CredencialPasskey.revocada_en.is_(None),
        )
    )
    user = db.get(Usuario, credential.usuario_id) if credential else None
    if credential is None or user is None or not user.activo or user.rol != RolUsuario.PACIENTE:
        challenge.consumido_en = now
        registrar_evento(
            db,
            actor=None,
            accion="INICIO_SESION_PASSKEY",
            recurso="credencial_passkey",
            resultado="RECHAZADO",
            codigo_resultado="CREDENCIAL_NO_RECONOCIDA",
        )
        db.commit()
        raise HTTPException(status_code=401, detail="La passkey no pudo verificarse.")
    try:
        verified = verify_authentication_response(
            credential=payload.credential,
            expected_challenge=challenge.challenge,
            expected_rp_id=settings.webauthn_rp_id,
            expected_origin=settings.webauthn_origin,
            credential_public_key=credential.clave_publica,
            credential_current_sign_count=credential.contador_firmas,
            require_user_verification=True,
        )
    except (InvalidAuthenticationResponse, ValueError, TypeError):
        challenge.consumido_en = now
        registrar_evento(
            db,
            actor=user,
            paciente_id=db.scalar(select(Paciente.id).where(Paciente.usuario_id == user.id)),
            accion="INICIO_SESION_PASSKEY",
            recurso="credencial_passkey",
            recurso_id=str(credential.id),
            resultado="RECHAZADO",
            codigo_resultado="PRUEBA_INVALIDA",
        )
        db.commit()
        raise HTTPException(status_code=401, detail="La passkey no pudo verificarse.") from None

    credential.contador_firmas = verified.new_sign_count
    credential.ultimo_uso_en = now
    challenge.consumido_en = now
    patient_id = db.scalar(select(Paciente.id).where(Paciente.usuario_id == user.id))
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient_id,
        accion="INICIO_SESION_PASSKEY",
        recurso="credencial_passkey",
        recurso_id=str(credential.id),
    )
    db.commit()
    clear_rate_limit(
        db, request, scope="passkey.login-verify.credential", subject=credential_subject
    )
    return {
        "access_token": create_access_token(str(user.id), user.rol.value),
        "token_type": "bearer",
        "rol": user.rol.value,
        "nombre_completo": user.nombre_completo,
    }
