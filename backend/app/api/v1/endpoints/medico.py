from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.auth.security import verify_password
from app.core.database import get_db
from app.models.lectura import EstadoSemaforo, Lectura
from app.models.paciente import Paciente
from app.models.seguimiento import Asignacion, ConfiguracionAlertas, Medico, TokenPaciente
from app.models.usuario import RolUsuario, Usuario
from app.schemas.administracion import (
    ConfiguracionUmbralesResponse,
    SeleccionMedicoPrincipalRequest,
    UmbralesConfig,
)
from app.schemas.lectura import LecturaResponse
from app.services.auditoria import registrar_evento

router = APIRouter(prefix="/medico", tags=["Portal médico"])


def _physician_profile(db: Session, user: Usuario) -> Medico:
    physician = db.scalar(select(Medico).where(Medico.usuario_id == user.id))
    if physician is None:
        raise HTTPException(status_code=403, detail="La cuenta médica no tiene perfil activo.")
    return physician


def _active_patient(db: Session, patient_id: int) -> Paciente:
    patient = db.scalar(
        select(Paciente)
        .join(Usuario, Usuario.id == Paciente.usuario_id)
        .where(Paciente.id == patient_id, Usuario.activo.is_(True))
    )
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    return patient


def _latest_patient_reading(db: Session, patient_id: int) -> Lectura | None:
    return db.scalar(
        select(Lectura)
        .where(Lectura.paciente_id == patient_id)
        .order_by(Lectura.fecha_hora.desc())
        .limit(1)
    )


def _patients_with_latest(
    db: Session,
    *,
    busqueda: str | None = None,
    estado: EstadoSemaforo | None = None,
) -> list[tuple[Paciente, str, Lectura]]:
    latest = (
        select(Lectura.paciente_id, func.max(Lectura.fecha_hora).label("ultima_fecha"))
        .group_by(Lectura.paciente_id)
        .subquery()
    )
    statement = (
        select(Paciente, func.concat(Usuario.nombre, " ", Usuario.apellidos), Lectura)
        .join(Usuario, Usuario.id == Paciente.usuario_id)
        .join(latest, latest.c.paciente_id == Paciente.id)
        .join(
            Lectura,
            (Lectura.paciente_id == Paciente.id)
            & (Lectura.fecha_hora == latest.c.ultima_fecha),
        )
        .where(Usuario.activo.is_(True))
    )
    if busqueda:
        statement = statement.where(
            func.concat(Usuario.nombre, " ", Usuario.apellidos).ilike(f"%{busqueda.strip()}%")
        )
    if estado:
        statement = statement.where(Lectura.estado == estado)
    rows = db.execute(statement).all()
    return [(patient, name, reading) for patient, name, reading in rows]


@router.post("/me/selecciones-medico-principal")
def seleccionar_medico_principal(
    payload: SeleccionMedicoPrincipalRequest,
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> dict:
    secret = payload.token
    physician = _physician_profile(db, user)
    now = datetime.now(timezone.utc)
    active_tokens = db.scalars(
        select(TokenPaciente).where(
            TokenPaciente.estado == "ACTIVO", TokenPaciente.vence_en > now
        )
    ).all()
    token = next((item for item in active_tokens if verify_password(secret, item.token_hash)), None)
    if token is None:
        registrar_evento(
            db,
            actor=user,
            accion="SELECCION_MEDICO_PRINCIPAL",
            recurso="asignacion",
            resultado="RECHAZADO",
            codigo_resultado="TOKEN_INVALIDO",
        )
        db.commit()
        raise HTTPException(status_code=400, detail="El token no es válido o no está disponible.")

    patient = db.scalar(
        select(Paciente).where(Paciente.id == token.paciente_id).with_for_update()
    )
    if patient is None:
        raise HTTPException(status_code=400, detail="El token no es válido o no está disponible.")
    previous = db.scalar(
        select(Asignacion).where(
            Asignacion.paciente_id == patient.id,
            Asignacion.es_medico_principal.is_(True),
            Asignacion.activa.is_(True),
        )
    )
    if previous and previous.medico_id == physician.id:
        return {"paciente_id": patient.id, "medico_id": physician.id, "resultado": "SIN_CAMBIOS"}
    previous_id = str(previous.id) if previous else None
    if previous:
        previous.activa = False
    existing = db.scalar(
        select(Asignacion).where(
            Asignacion.paciente_id == patient.id,
            Asignacion.medico_id == physician.id,
        )
    )
    if existing:
        existing.activa = True
        existing.es_medico_principal = True
        existing.fecha_asignacion = now
        assignment = existing
    else:
        assignment = Asignacion(
            paciente_id=patient.id,
            medico_id=physician.id,
            es_medico_principal=True,
            activa=True,
        )
        db.add(assignment)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="MEDICO_PRINCIPAL_CAMBIADO",
        recurso="asignacion",
        recurso_id=str(assignment.id),
        metadatos={"asignacion_anterior_id": previous_id, "asignacion_nueva_id": str(assignment.id)},
    )
    db.commit()
    return {"paciente_id": patient.id, "medico_id": physician.id, "asignacion_id": assignment.id}


@router.get("/pacientes")
def listar_pacientes(
    busqueda: str | None = Query(default=None, max_length=150),
    estado: EstadoSemaforo | None = None,
    sin_lecturas_horas: int = Query(default=72, ge=1, le=8760),
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> list[dict]:
    _physician_profile(db, user)
    now = datetime.now(timezone.utc)
    return [
        {
            "paciente_id": patient.id,
            "nombre_completo": name,
            "ultima_lectura": LecturaResponse.model_validate(reading),
            "estado": reading.estado,
            "sin_lecturas_recientes": reading.fecha_hora < now - timedelta(hours=sin_lecturas_horas),
        }
        for patient, name, reading in _patients_with_latest(db, busqueda=busqueda, estado=estado)
    ]


@router.get("/pacientes/{paciente_id}")
def detalle_paciente(
    paciente_id: int,
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> dict:
    _physician_profile(db, user)
    patient = _active_patient(db, paciente_id)
    latest = _latest_patient_reading(db, patient.id)
    if latest is None:
        raise HTTPException(status_code=404, detail="Paciente sin alta activa.")
    name = db.scalar(
        select(func.concat(Usuario.nombre, " ", Usuario.apellidos)).where(
            Usuario.id == patient.usuario_id
        )
    )
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="DETALLE_PACIENTE_CONSULTADO",
        recurso="paciente",
        recurso_id=str(patient.id),
    )
    db.commit()
    return {
        "paciente_id": patient.id,
        "nombre_completo": name,
        "ultima_lectura": LecturaResponse.model_validate(latest),
        "estado": latest.estado,
    }


@router.get("/dashboard")
def dashboard(
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> dict:
    _physician_profile(db, user)
    patients = _patients_with_latest(db)
    counts = {"VERDE": 0, "AMARILLO": 0, "ROJO": 0, "SIN_CLASIFICAR": 0}
    priority = []
    for patient, name, reading in patients:
        counts[reading.estado.value] += 1
        if reading.estado in (EstadoSemaforo.AMARILLO, EstadoSemaforo.ROJO):
            priority.append({
                "paciente_id": patient.id,
                "nombre_completo": name,
                "ultima_lectura": LecturaResponse.model_validate(reading),
                "estado": reading.estado,
            })
    priority.sort(key=lambda row: (row["estado"] != EstadoSemaforo.ROJO, row["nombre_completo"]))
    return {
        "total_pacientes": len(patients),
        "verdes": counts["VERDE"],
        "amarillos": counts["AMARILLO"],
        "rojos": counts["ROJO"],
        "sin_clasificar": counts["SIN_CLASIFICAR"],
        "pacientes_prioritarios": priority,
    }


@router.get("/alertas")
def listar_alertas(
    gravedad: Literal["TODAS", "ROJA", "AMARILLA"] = "TODAS",
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> list[dict]:
    _physician_profile(db, user)
    wanted = {
        "TODAS": (EstadoSemaforo.ROJO, EstadoSemaforo.AMARILLO),
        "ROJA": (EstadoSemaforo.ROJO,),
        "AMARILLA": (EstadoSemaforo.AMARILLO,),
    }[gravedad]
    return [
        {
            "paciente_id": patient.id,
            "nombre_completo": name,
            "ultima_lectura": LecturaResponse.model_validate(reading),
            "estado": reading.estado,
        }
        for patient, name, reading in _patients_with_latest(db)
        if reading.estado in wanted
    ]


@router.get("/pacientes/{paciente_id}/umbrales", response_model=ConfiguracionUmbralesResponse)
def consultar_umbrales(
    paciente_id: int,
    _: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> ConfiguracionUmbralesResponse:
    patient = _active_patient(db, paciente_id)
    config = db.scalar(
        select(ConfiguracionAlertas).where(ConfiguracionAlertas.paciente_id == patient.id)
    )
    if config is None:
        return ConfiguracionUmbralesResponse(paciente_id=patient.id, configurada=False, umbrales=None)
    return ConfiguracionUmbralesResponse(
        paciente_id=patient.id,
        configurada=True,
        umbrales=UmbralesConfig.model_validate(config, from_attributes=True),
    )


@router.put("/pacientes/{paciente_id}/umbrales", response_model=ConfiguracionUmbralesResponse)
def actualizar_umbrales(
    paciente_id: int,
    payload: UmbralesConfig,
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> ConfiguracionUmbralesResponse:
    physician = _physician_profile(db, user)
    patient = _active_patient(db, paciente_id)
    principal = db.scalar(
        select(Asignacion.id).where(
            Asignacion.paciente_id == patient.id,
            Asignacion.medico_id == physician.id,
            Asignacion.es_medico_principal.is_(True),
            Asignacion.activa.is_(True),
        )
    )
    if principal is None:
        raise HTTPException(status_code=403, detail="Solo el médico principal puede modificar umbrales.")
    config = db.scalar(
        select(ConfiguracionAlertas).where(ConfiguracionAlertas.paciente_id == patient.id)
    )
    if config is None:
        config = ConfiguracionAlertas(paciente_id=patient.id)
        db.add(config)
    before = {
        key: getattr(config, key)
        for key in (
            "sistolica_amarilla", "sistolica_roja", "diastolica_amarilla",
            "diastolica_roja", "sistolica_aislada_roja_desde", "pulso_rojo_menor_que",
        )
    }
    for key, value in payload.model_dump().items():
        setattr(config, key, value)
    config.actualizado_en = datetime.now(timezone.utc)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="UMBRALES_ACTUALIZADOS",
        recurso="configuracion_alertas",
        recurso_id=str(config.id),
        metadatos={"cambio": any(before.get(k) != v for k, v in payload.model_dump().items())},
    )
    db.commit()
    return ConfiguracionUmbralesResponse(
        paciente_id=patient.id,
        configurada=True,
        umbrales=UmbralesConfig.model_validate(config, from_attributes=True),
    )
