from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt
from webauthn.helpers.exceptions import InvalidRegistrationResponse

from app.api.v1.endpoints import passkeys
from app.auth.security import create_access_token
from app.core.config import settings
from app.models.paciente import Paciente
from app.models.seguimiento import SolicitudReactivacionToken, TokenPaciente
from app.models.seguridad import ActivacionPasskey, WebAuthnChallenge
from app.models.usuario import RolUsuario
from tests.helpers import make_patient, make_user


def test_token_paciente_se_reactiva_con_autenticacion_admin_reciente(
    client, db, act_as
):
    _, patient = make_patient(db)
    admin = make_user(db, RolUsuario.ADMIN, email="admin@example.test")
    token = TokenPaciente(
        paciente_id=patient.id,
        token_hash="hash-no-usado-en-esta-ruta",
        estado="REVOCADO",
        emitido_en=datetime.now(timezone.utc) - timedelta(days=20),
        revocado_en=datetime.now(timezone.utc),
        vence_en=datetime.now(timezone.utc) - timedelta(days=1),
    )
    request = SolicitudReactivacionToken(
        paciente_id=patient.id, estado="PENDIENTE"
    )
    db.add_all([token, request])
    db.commit()

    claims = {
        "sub": str(admin.id),
        "rol": "ADMIN",
        "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        "iat": datetime.now(timezone.utc),
        "jti": "test-recent-admin-session",
        "reauth_at": datetime.now(timezone.utc).timestamp(),
    }
    access_token = jwt.encode(claims, settings.secret_key, algorithm=settings.algorithm)
    act_as(admin)
    response = client.post(
        f"/api/v1/admin/solicitudes-token/{request.id}/reactivar",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 200
    assert response.json()["token_estado"] == "ACTIVO"
    db.refresh(token)
    db.refresh(request)
    assert token.estado == "ACTIVO"
    assert request.estado == "RESUELTA"
    assert token.vence_en.year >= datetime.now(timezone.utc).year + 1


def test_jwt_de_sesion_contiene_sujeto_y_rol():
    token = create_access_token("42", "PACIENTE")
    claims = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
    assert claims["sub"] == "42"
    assert claims["rol"] == "PACIENTE"
    assert claims["jti"]


def test_reactivacion_rechaza_reautenticacion_admin_vencida(client, db, act_as):
    _, patient = make_patient(db)
    admin = make_user(db, RolUsuario.ADMIN, email="admin@example.test")
    token = TokenPaciente(
        paciente_id=patient.id,
        token_hash="hash-no-usado-en-esta-ruta",
        estado="REVOCADO",
        vence_en=datetime.now(timezone.utc) - timedelta(days=1),
    )
    request = SolicitudReactivacionToken(paciente_id=patient.id, estado="PENDIENTE")
    db.add_all([token, request])
    db.commit()
    now = datetime.now(timezone.utc)
    stale_claims = {
        "sub": str(admin.id),
        "rol": "ADMIN",
        "exp": now + timedelta(minutes=5),
        "iat": now,
        "jti": "test-stale-admin-session",
        "reauth_at": (now - timedelta(minutes=10)).timestamp(),
    }
    access_token = jwt.encode(
        stale_claims, settings.secret_key, algorithm=settings.algorithm
    )
    act_as(admin)

    response = client.post(
        f"/api/v1/admin/solicitudes-token/{request.id}/reactivar",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 403
    db.refresh(token)
    db.refresh(request)
    assert token.estado == "REVOCADO"
    assert request.estado == "PENDIENTE"


def test_desafio_webauthn_se_consume_tras_fallo_terminal(
    client, db, monkeypatch
):
    operator = make_user(db, RolUsuario.ADMIN, email="admin@example.test")
    code = "activation-code-for-webauthn-test"
    activation = ActivacionPasskey(
        codigo_hash=code,
        proposito="ALTA",
        iniciada_por=operator.id,
        vence_en=datetime.now(timezone.utc) + timedelta(minutes=10),
        creada_en=datetime.now(timezone.utc),
    )
    db.add(activation)
    db.commit()
    monkeypatch.setattr(passkeys, "verify_password", lambda supplied, stored: supplied == stored)

    options = client.post(
        "/api/v1/paciente/activaciones-passkey/opciones", json={"codigo": code}
    )
    assert options.status_code == 200
    challenge_id = UUID(options.json()["challenge_id"])

    def invalid_proof(**_kwargs):
        raise InvalidRegistrationResponse("invalid test credential")

    monkeypatch.setattr(passkeys, "verify_registration_response", invalid_proof)
    payload = {
        "codigo": code,
        "challenge_id": str(challenge_id),
        "credential": {"response": {}},
    }
    failed = client.post("/api/v1/paciente/activaciones-passkey/completar", json=payload)
    assert failed.status_code == 401
    stored_challenge = db.get(WebAuthnChallenge, challenge_id)
    assert stored_challenge is not None
    assert stored_challenge.consumido_en is not None

    retry = client.post("/api/v1/paciente/activaciones-passkey/completar", json=payload)
    assert retry.status_code == 400
