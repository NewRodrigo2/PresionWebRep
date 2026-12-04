from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.usuario import RolUsuario


class UsuarioBase(BaseModel):
    rol: RolUsuario
    nombre: str = Field(..., min_length=1, max_length=100)
    apellidos: str = Field(..., min_length=1, max_length=150)
    correo: EmailStr | None = None
    activo: bool = True


class UsuarioCreate(UsuarioBase):
    password: str | None = Field(default=None, min_length=8, max_length=128)


class UsuarioResponse(UsuarioBase):
    id: int
    fecha_creacion: datetime

    model_config = ConfigDict(from_attributes=True)


class PacienteResponse(BaseModel):
    id: int
    usuario_id: int
    consentimiento_expreso: bool
    consentimiento_fecha: datetime | None = None
    fecha_nacimiento: date | None = None
    sexo: str | None = None
    telefono: str | None = None
    observaciones: str | None = None
    fecha_registro: datetime

    model_config = ConfigDict(from_attributes=True)
