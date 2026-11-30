import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.models.lectura import EstadoSemaforo


class LecturaCreate(BaseModel):
    sistolica: int = Field(..., ge=50, le=350, description="Presión sistólica (mmHg)")
    diastolica: int = Field(..., ge=30, le=250, description="Presión diastólica (mmHg)")
    pulso: int = Field(..., ge=25, le=300, description="Frecuencia cardíaca / pulso (lpm)")
    notas: str | None = Field(default=None, max_length=300)
    tomada_en: datetime | None = None

    @model_validator(mode="after")
    def validar_coherencia_presion(self) -> "LecturaCreate":
        # En la mayoría de las lecturas clínicas, la presión sistólica es mayor que la diastólica.
        if self.sistolica <= self.diastolica:
            raise ValueError(
                "La presión sistólica debe ser mayor que la presión diastólica."
            )
        return self


class LecturaResponse(BaseModel):
    id: uuid.UUID
    paciente_id: uuid.UUID
    sistolica: int
    diastolica: int
    pulso: int
    estado_semaforo: EstadoSemaforo
    notas: str | None = None
    tomada_en: datetime
    registrada_en: datetime

    model_config = ConfigDict(from_attributes=True)