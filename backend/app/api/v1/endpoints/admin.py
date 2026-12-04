import secrets
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.auth.security import hash_password
from app.core.database import get_db
from app.models.paciente import Paciente
from app.models.seguimiento import Asignacion, ConfiguracionAlertas, Medico, TokenPaciente
from app.models.usuario import RolUsuario, Usuario
from app.schemas.administracion import (
    CrearMedicoRequest,
    CrearPacienteRequest,
    TokenSeleccionResponse,
)
from app.services.auditoria import registrar_evento
from app.services.tiempo import sumar_meses

router = APIRouter(prefix="/admin", tags=["Administración"])


@router.post("/medicos", status_code=status.HTTP_201_CREATED)
def crear_medico(
    payload: CrearMedicoRequest,
    admin: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
    correo = str(payload.correo).lower()
    if db.scalar(select(Usuario.id).where(func.lower(Usuario.correo) == correo)):
        raise HTTPException(status_code=409, detail="El correo ya está registrado.")
    user = Usuario(
        rol=RolUsuario.MEDICO,
        nombre=payload.nombre,
        apellidos=payload.apellidos,
        correo=correo,
        password_hash=hash_password(payload.password),
        activo=True,
    )
    db.add(user)
    db.flush()
    physician = Medico(
        usuario_id=user.id,
        especialidad=payload.especialidad,
        cedula_profesional=payload.cedula_profesional,
        telefono=payload.telefono,
    )
    db.add(physician)
    registrar_evento(
        db, actor=admin, accion="MEDICO_CREADO", recurso="usuario", recurso_id=str(user.id)
    )
    db.commit()
    return {"usuario_id": user.id, "medico_id": physician.id, "nombre_completo": user.nombre_completo}


@router.post("/pacientes", status_code=status.HTTP_201_CREATED)
def crear_paciente(
    payload: CrearPacienteRequest,
    admin: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> dict:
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
        observaciones=payload.observaciones,
        consentimiento_expreso=False,
    )
    db.add(patient)
    db.flush()
    # Las altas nuevas parten con el protocolo inicial aprobado (DOC-400).
    db.add(ConfiguracionAlertas(paciente_id=patient.id))
    registrar_evento(
        db,
        actor=admin,
        paciente_id=patient.id,
        accion="PACIENTE_CREADO",
        recurso="paciente",
        recurso_id=str(patient.id),
    )
    db.commit()
    return {"usuario_id": user.id, "paciente_id": patient.id, "nombre_completo": user.nombre_completo}


@router.post(
    "/pacientes/{paciente_id}/token-seleccion",
    response_model=TokenSeleccionResponse,
    status_code=status.HTTP_201_CREATED,
)
def generar_token_seleccion(
    paciente_id: int,
    admin: Usuario = Depends(require_roles(RolUsuario.ADMIN)),
    db: Session = Depends(get_db),
) -> TokenSeleccionResponse:
    patient = db.get(Paciente, paciente_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    existing = db.scalar(select(TokenPaciente).where(TokenPaciente.paciente_id == patient.id))
    if existing is not None:
        raise HTTPException(status_code=409, detail="El paciente ya tiene un token asignado.")
    secret = secrets.token_urlsafe(32)
    now = datetime.now(timezone.utc)
    expires = sumar_meses(now, 12)
    token = TokenPaciente(
        paciente_id=patient.id,
        token_hash=hash_password(secret),
        estado="ACTIVO",
        emitido_en=now,
        vence_en=expires,
    )
    db.add(token)
    db.flush()
    registrar_evento(
        db,
        actor=admin,
        paciente_id=patient.id,
        accion="TOKEN_SELECCION_GENERADO",
        recurso="token_paciente",
        recurso_id=str(token.id),
        metadatos={"vence_en": expires.isoformat()},
    )
    db.commit()
    return TokenSeleccionResponse(paciente_id=patient.id, token=secret, vence_en=expires)


@router.get("/asignaciones")
def listar_asignaciones(
    _: Usuario = Depends(require_roles(RolUsuario.ADMIN)), db: Session = Depends(get_db)
) -> list[dict]:
    rows = db.execute(
        select(Asignacion, func.concat(Usuario.nombre, " ", Usuario.apellidos))
        .join(Medico, Medico.id == Asignacion.medico_id)
        .join(Usuario, Usuario.id == Medico.usuario_id)
        .order_by(Asignacion.fecha_asignacion.desc())
    ).all()
    return [
        {
            "asignacion_id": relation.id,
            "medico_id": relation.medico_id,
            "medico_nombre": name,
            "paciente_id": relation.paciente_id,
            "es_medico_principal": relation.es_medico_principal,
            "activa": relation.activa,
            "fecha_asignacion": relation.fecha_asignacion,
        }
        for relation, name in rows
    ]
