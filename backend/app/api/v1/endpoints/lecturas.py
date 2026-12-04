from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth.dependencies import require_roles
from app.core.database import get_db
from app.models.lectura import Lectura
from app.models.paciente import Paciente
from app.models.seguimiento import ConfiguracionAlertas
from app.models.usuario import RolUsuario, Usuario
from app.schemas.lectura import LecturaCreate, LecturaResponse
from app.services.auditoria import registrar_evento
from app.services.semaforo import evaluar_semaforo

router = APIRouter(tags=["Lecturas"])


def _paciente_del_usuario(db: Session, user: Usuario) -> Paciente:
    patient = db.scalar(select(Paciente).where(Paciente.usuario_id == user.id))
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    return patient


def _paciente_existente(db: Session, patient_id: int) -> Paciente:
    patient = db.scalar(
        select(Paciente)
        .join(Usuario, Usuario.id == Paciente.usuario_id)
        .where(Paciente.id == patient_id, Usuario.activo.is_(True))
    )
    if patient is None:
        raise HTTPException(status_code=404, detail="Paciente no encontrado.")
    return patient


def _desde_dias(dias: int | None) -> datetime | None:
    return datetime.now(timezone.utc) - timedelta(days=dias) if dias else None


@router.post(
    "/lecturas",
    response_model=LecturaResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_lectura(
    payload: LecturaCreate,
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> Lectura:
    patient = _paciente_del_usuario(db, user)
    config = db.scalar(
        select(ConfiguracionAlertas).where(ConfiguracionAlertas.paciente_id == patient.id)
    )
    now = datetime.now(timezone.utc)
    reading = Lectura(
        paciente_id=patient.id,
        sistolica=payload.sistolica,
        diastolica=payload.diastolica,
        pulso=payload.pulso,
        estado=evaluar_semaforo(
            configuracion=config,
            sistolica=payload.sistolica,
            diastolica=payload.diastolica,
            pulso=payload.pulso,
        ),
        comentarios=payload.comentarios,
        zona_horaria_registro=payload.zona_horaria_registro,
        fecha_hora=now,
        creado_en=now,
    )
    db.add(reading)
    db.flush()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="LECTURA_REGISTRADA",
        recurso="lectura",
        recurso_id=str(reading.id),
    )
    db.commit()
    db.refresh(reading)
    return reading


@router.get("/lecturas/me", response_model=list[LecturaResponse])
def listar_lecturas_propias(
    dias: int | None = Query(default=None, description="Filtra por 7, 30 o 90 días."),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> list[Lectura]:
    if dias not in (None, 7, 30, 90):
        raise HTTPException(status_code=422, detail="dias debe ser 7, 30, 90 o omitirse.")
    patient = _paciente_del_usuario(db, user)
    statement = select(Lectura).where(Lectura.paciente_id == patient.id)
    if dias:
        statement = statement.where(Lectura.fecha_hora >= _desde_dias(dias))
    return list(
        db.scalars(statement.order_by(Lectura.fecha_hora.desc()).offset(offset).limit(limit)).all()
    )


@router.get("/lecturas/me/graficas")
def graficas_propias(
    periodo: Literal["7d", "30d", "90d", "all"] = "30d",
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> dict:
    patient = _paciente_del_usuario(db, user)
    days = {"7d": 7, "30d": 30, "90d": 90}.get(periodo)
    statement = select(Lectura).where(Lectura.paciente_id == patient.id)
    if days:
        statement = statement.where(Lectura.fecha_hora >= _desde_dias(days))
    readings = db.scalars(statement.order_by(Lectura.fecha_hora.asc())).all()
    return {
        "periodo": periodo,
        "lecturas": [LecturaResponse.model_validate(item) for item in readings],
    }


@router.get("/lecturas/me/{lectura_id}", response_model=LecturaResponse)
def obtener_lectura_propia(
    lectura_id: int,
    user: Usuario = Depends(require_roles(RolUsuario.PACIENTE)),
    db: Session = Depends(get_db),
) -> Lectura:
    patient = _paciente_del_usuario(db, user)
    reading = db.scalar(
        select(Lectura).where(Lectura.id == lectura_id, Lectura.paciente_id == patient.id)
    )
    if reading is None:
        raise HTTPException(status_code=404, detail="Lectura no encontrada.")
    return reading


@router.get("/medico/pacientes/{paciente_id}/lecturas", response_model=list[LecturaResponse])
def listar_lecturas_medico(
    paciente_id: int,
    dias: int | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> list[Lectura]:
    if dias not in (None, 7, 30, 90):
        raise HTTPException(status_code=422, detail="dias debe ser 7, 30, 90 o omitirse.")
    patient = _paciente_existente(db, paciente_id)
    statement = select(Lectura).where(Lectura.paciente_id == patient.id)
    if dias:
        statement = statement.where(Lectura.fecha_hora >= _desde_dias(dias))
    readings = list(
        db.scalars(statement.order_by(Lectura.fecha_hora.desc()).offset(offset).limit(limit)).all()
    )
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="LECTURAS_CONSULTADAS",
        recurso="paciente",
        recurso_id=str(patient.id),
        metadatos={"cantidad": len(readings)},
    )
    db.commit()
    return readings


@router.get("/medico/pacientes/{paciente_id}/graficas")
def graficas_medico(
    paciente_id: int,
    periodo: Literal["7d", "30d", "90d", "all"] = "30d",
    user: Usuario = Depends(require_roles(RolUsuario.MEDICO)),
    db: Session = Depends(get_db),
) -> dict:
    patient = _paciente_existente(db, paciente_id)
    days = {"7d": 7, "30d": 30, "90d": 90}.get(periodo)
    statement = select(Lectura).where(Lectura.paciente_id == patient.id)
    if days:
        statement = statement.where(Lectura.fecha_hora >= _desde_dias(days))
    readings = db.scalars(statement.order_by(Lectura.fecha_hora.asc())).all()
    registrar_evento(
        db,
        actor=user,
        paciente_id=patient.id,
        accion="GRAFICAS_CONSULTADAS",
        recurso="paciente",
        recurso_id=str(patient.id),
        metadatos={"cantidad": len(readings)},
    )
    db.commit()
    config = db.scalar(
        select(ConfiguracionAlertas).where(ConfiguracionAlertas.paciente_id == patient.id)
    )
    return {
        "periodo": periodo,
        "umbrales": (
            {
                "sistolica_amarilla": config.sistolica_amarilla,
                "sistolica_roja": config.sistolica_roja,
                "diastolica_amarilla": config.diastolica_amarilla,
                "diastolica_roja": config.diastolica_roja,
                "sistolica_aislada_roja_desde": config.sistolica_aislada_roja_desde,
                "pulso_rojo_menor_que": config.pulso_rojo_menor_que,
            }
            if config
            else None
        ),
        "lecturas": [LecturaResponse.model_validate(item) for item in readings],
    }
