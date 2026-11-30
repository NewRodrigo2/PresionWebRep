import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.lectura import Lectura
from app.models.paciente import Paciente
from app.schemas.lectura import LecturaCreate, LecturaResponse
from app.services.semaforo import evaluar_semaforo

router = APIRouter(prefix="/lecturas", tags=["Lecturas"])


@router.post(
    "/pacientes/{paciente_id}",
    response_model=LecturaResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_lectura(
    paciente_id: uuid.UUID,
    payload: LecturaCreate,
    db: Session = Depends(get_db),
) -> Lectura:
    paciente = db.get(Paciente, paciente_id)
    if paciente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado.",
        )

    estado = evaluar_semaforo(
        paciente=paciente,
        sistolica=payload.sistolica,
        diastolica=payload.diastolica,
        pulso=payload.pulso,
    )

    ahora = datetime.now(timezone.utc)
    nueva_lectura = Lectura(
        paciente_id=paciente.id,
        sistolica=payload.sistolica,
        diastolica=payload.diastolica,
        pulso=payload.pulso,
        estado_semaforo=estado,
        notas=payload.notas,
        tomada_en=payload.tomada_en or ahora,
        registrada_en=ahora,
    )

    db.add(nueva_lectura)
    db.commit()
    db.refresh(nueva_lectura)
    return nueva_lectura


@router.get(
    "/pacientes/{paciente_id}",
    response_model=list[LecturaResponse],
)
def listar_lecturas_paciente(
    paciente_id: uuid.UUID,
    limite: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
) -> list[Lectura]:
    paciente = db.get(Paciente, paciente_id)
    if paciente is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado.",
        )

    stmt = (
        select(Lectura)
        .where(Lectura.paciente_id == paciente_id)
        .order_by(Lectura.tomada_en.desc())
        .limit(limite)
    )
    return list(db.scalars(stmt).all())