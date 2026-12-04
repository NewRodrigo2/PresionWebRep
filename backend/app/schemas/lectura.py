from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.models.lectura import EstadoSemaforo


class LecturaCreate(BaseModel):
    sistolica: int = Field(ge=80, le=300)
    diastolica: int = Field(ge=40, le=200)
    pulso: int = Field(ge=30, le=250)
    zona_horaria_registro: str = Field(min_length=1, max_length=64)
    comentarios: str | None = Field(default=None, max_length=500)

    @field_validator("zona_horaria_registro")
    @classmethod
    def validar_zona_iana(cls, value: str) -> str:
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Debe ser una zona horaria IANA válida.") from None
        return value

    @model_validator(mode="after")
    def validar_coherencia_presion(self) -> "LecturaCreate":
        if self.sistolica <= self.diastolica:
            raise ValueError("La presión sistólica debe ser mayor que la presión diastólica.")
        return self


class LecturaResponse(BaseModel):
    id: int
    paciente_id: int
    fecha_hora: datetime
    creado_en: datetime
    zona_horaria_registro: str
    sistolica: int
    diastolica: int
    pulso: int
    estado: EstadoSemaforo
    comentarios: str | None = None
    origen: str

    model_config = ConfigDict(from_attributes=True)
