from datetime import date
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class SolicitarOpcionesActivacion(BaseModel):
    codigo: str = Field(min_length=20, max_length=200)


class CompletarActivacionPasskey(BaseModel):
    codigo: str = Field(min_length=20, max_length=200)
    challenge_id: UUID
    credential: dict
    nombre: str | None = Field(default=None, min_length=1, max_length=100)
    apellidos: str | None = Field(default=None, min_length=1, max_length=150)
    correo: EmailStr | None = None
    fecha_nacimiento: date | None = None
    sexo: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=50)


class RespuestaWebAuthn(BaseModel):
    challenge_id: UUID
    credential: dict
