import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.usuario import RolUsuario


class UsuarioBase(BaseModel):
    rol: RolUsuario
    nombre_completo: str = Field(..., min_length=2, max_length=150)
    correo: EmailStr | None = None
    activo: bool = True


class UsuarioCreate(UsuarioBase):
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UsuarioResponse(UsuarioBase):
    id: uuid.UUID
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)


class PacienteUmbralesUpdate(BaseModel):
    sistolica_alta: int | None = Field(default=None, ge=80, le=300)
    diastolica_alta: int | None = Field(default=None, ge=40, le=200)
    pulso_bajo: int | None = Field(default=50, ge=25, le=150)
    consentimiento_expreso: bool | None = None


class PacienteResponse(BaseModel):
    id: uuid.UUID
    usuario_id: uuid.UUID
    consentimiento_expreso: bool
    consentimiento_fecha: datetime | None = None
    sistolica_alta: int | None = None
    diastolica_alta: int | None = None
    pulso_bajo: int | None = None
    creado_en: datetime

    model_config = ConfigDict(from_attributes=True)