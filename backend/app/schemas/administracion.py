from datetime import date, datetime

from pydantic import BaseModel, EmailStr, Field, model_validator


class CrearMedicoRequest(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=150)
    correo: EmailStr
    password: str = Field(min_length=8, max_length=128)
    especialidad: str | None = Field(default=None, max_length=120)
    cedula_profesional: str | None = Field(default=None, max_length=60)
    telefono: str | None = Field(default=None, max_length=50)


class CrearPacienteRequest(BaseModel):
    nombre: str = Field(min_length=1, max_length=100)
    apellidos: str = Field(min_length=1, max_length=150)
    correo: EmailStr | None = None
    fecha_nacimiento: date | None = None
    sexo: str | None = Field(default=None, max_length=20)
    telefono: str | None = Field(default=None, max_length=50)
    observaciones: str | None = None


class UmbralesConfig(BaseModel):
    sistolica_amarilla: int = Field(ge=80, le=300)
    sistolica_roja: int = Field(ge=80, le=300)
    diastolica_amarilla: int = Field(ge=40, le=200)
    diastolica_roja: int = Field(ge=40, le=200)
    sistolica_aislada_roja_desde: int = Field(default=141, ge=141, le=300)
    pulso_rojo_menor_que: int = Field(default=50, ge=25, le=150)

    @model_validator(mode="after")
    def validar_orden(self):
        if self.sistolica_amarilla >= self.sistolica_roja:
            raise ValueError("El umbral sistólico amarillo debe ser menor que el rojo.")
        if self.diastolica_amarilla >= self.diastolica_roja:
            raise ValueError("El umbral diastólico amarillo debe ser menor que el rojo.")
        return self


class ConfiguracionUmbralesResponse(BaseModel):
    paciente_id: int
    configurada: bool
    umbrales: UmbralesConfig | None = None


class TokenSeleccionResponse(BaseModel):
    paciente_id: int
    token: str
    vence_en: datetime


class SeleccionMedicoPrincipalRequest(BaseModel):
    token: str = Field(min_length=1, max_length=200)
