DOC-500 — Diseño de API REST (FastAPI)
Versión: 1.0

Estado: Borrador para revisión

Proyecto: Monitor de Presión Arterial para Seguimiento Médico

Base documental: DOC-102, DOC-202, DOC-203, DOC-301 y DOC-400

1. Objetivo y Principios de la API
Definir el contrato REST del backend monolítico modular en FastAPI consumido por la PWA del paciente y el portal web del médico (y por las tareas administrativas del rol ADMIN), respetando las reglas de DOC-301 y DOC-400:

    • Un solo backend REST sobre HTTPS: Rutas versionadas bajo /api/v1 con autenticación JWT (Authorization: Bearer <token>) y control estricto por rol (PACIENTE, MEDICO, ADMIN) y relación/asignación clínica.
    • Separación de capas: Los routers en app/api/ reciben y serializan datos mediante esquemas Pydantic (app/schemas/), delegan la lógica de negocio y el cálculo de estados (VERDE, AMARILLO, ROJO) a app/services/, y acceden a PostgreSQL mediante app/repositories/.
    • Formato uniforme de errores: Todas las respuestas de error siguen una estructura homogénea para facilitar el manejo en la PWA y en el portal médico.
2. Convenciones Generales
2.1 Autenticación y Autorización
    • Salvo POST /api/v1/auth/login, todos los endpoints requieren un JWT válido en el encabezado Authorization: Bearer <access_token>.
    • El token incluye sub (ID de usuario), rol (PACIENTE, MEDICO, ADMIN) y exp.
    • Un PACIENTE solo puede consultar o registrar sus propias lecturas y ver su propio perfil/gráficas.
    • Un MEDICO solo puede consultar pacientes asignados de forma activa en asignaciones (activa = TRUE).
    • Un ADMIN gestiona altas y asignaciones (CU-201, CU-202, CU-203).
2.2 Formato de Respuesta de Error
JSON
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "La presión sistólica debe ser mayor que la diastólica.",
    "details": []
  }
}
2.3 Códigos de Estado HTTP Estándar
    • 200 OK: Consulta o actualización exitosa.
    • 201 Created: Recurso creado (lectura registrada, usuario creado, asignación creada).
    • 400 Bad Request: Regla de negocio inválida o solicitud mal formada.
    • 401 Unauthorized: Token ausente, inválido o expirado, o credenciales incorrectas en login.
    • 403 Forbidden: El rol o la asignación no autoriza la acción solicitada.
    • 404 Not Found: Recurso inexistente o no accesible para el usuario actual.
    • 409 Conflict: Conflicto de unicidad (por ejemplo, correo duplicado o asignación duplicada).
    • 422 Unprocessable Entity: Error de validación de tipos o rangos en esquemas Pydantic.
    • 500 Internal Server Error: Error inesperado del servidor o base de datos.
3. Catálogo de Endpoints Principales (/api/v1)
3.1 Autenticación y Cuenta (CU-001, CU-101, P-001, P-007, P-008, M-001, M-009, M-010)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/auth/login	Público	Autentica por email y password y devuelve JWT + datos básicos del usuario.	200, 401, 422
GET	/api/v1/auth/me	PACIENTE, MEDICO, ADMIN	Obtiene el perfil del usuario autenticado (y datos específicos de paciente o médico).	200, 401
POST	/api/v1/auth/change-password	PACIENTE, MEDICO, ADMIN	Cambia la contraseña validando la actual, longitud mínima de 8 caracteres y coincidencia.	200, 400, 401, 422
3.2 Lecturas, Historial y Gráficas del Paciente (CU-002 a CU-004, CU-301 a CU-303, P-002 a P-006)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/lecturas	PACIENTE	Registra una lectura manual (sistolica, diastolica, pulso, opcional fecha_hora y comentarios), asigna creado_en y calcula estado (VERDE, AMARILLO, ROJO).	201, 400, 401, 403, 422
GET	/api/v1/lecturas/me	PACIENTE	Lista el historial del paciente autenticado. Soporta dias (7, 30, 90 o vacío para todo), limit y offset.	200, 401, 403
GET	/api/v1/lecturas/me/{lectura_id}	PACIENTE	Obtiene el detalle de una lectura propia (P-005) con su estado calculado.	200, 401, 403, 404
GET	/api/v1/lecturas/me/graficas	PACIENTE	Devuelve series ordenadas cronológicamente (sistolica, diastolica, pulso, fecha_hora, estado) para periodo (7d, 30d, 90d, all).	200, 401, 403, 422
3.3 Dashboard, Alertas, Pacientes y Umbrales del Médico (CU-102 a CU-106, M-002 a M-008)
Método	Ruta	Rol	Descripción	Códigos HTTP
GET	/api/v1/medico/dashboard	MEDICO	Retorna conteos (total_pacientes, verdes, amarillos, rojos) y pacientes prioritarios en alerta (M-002).	200, 401, 403
GET	/api/v1/medico/pacientes	MEDICO	Lista pacientes asignados con última lectura, estado y última actualización. Soporta buscar, estado (VERDE, AMARILLO, ROJO) y sin_lecturas_horas.	200, 401, 403
GET	/api/v1/medico/pacientes/{paciente_id}	MEDICO	Devuelve ficha clínica del paciente asignado, última lectura y estado actual (M-004).	200, 401, 403, 404
GET	/api/v1/medico/pacientes/{paciente_id}/lecturas	MEDICO	Consulta el historial completo o filtrado por dias (7, 30, 90 o todo) de un paciente asignado (M-005).	200, 401, 403, 404
GET	/api/v1/medico/pacientes/{paciente_id}/graficas	MEDICO	Obtiene series temporales y umbrales activos para graficar evolución del paciente (M-006).	200, 401, 403, 404
GET	/api/v1/medico/alertas	MEDICO	Lista pacientes en estado AMARILLO o ROJO (M-007). Soporta gravedad (TODAS, ROJA, AMARILLA).	200, 401, 403
GET	/api/v1/medico/umbrales	MEDICO	Obtiene la configuración actual de umbrales del médico (M-008).	200, 401, 403
PUT	/api/v1/medico/umbrales	MEDICO	Actualiza o restaura los umbrales de alerta del médico y recalcula estados vigentes (CU-106, M-008).	200, 400, 401, 403, 422
3.4 Gestión Operativa del Administrador (CU-201 a CU-203)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/admin/medicos	ADMIN	Crea usuario con rol MEDICO, su registro en medicos y su configuración inicial de alertas (CU-201).	201, 400, 401, 403, 409, 422
POST	/api/v1/admin/pacientes	ADMIN	Crea usuario con rol PACIENTE y su registro en pacientes (CU-202).	201, 400, 401, 403, 409, 422
POST	/api/v1/admin/asignaciones	ADMIN	Asigna o reactiva la relación entre un medico_id y un paciente_id (CU-203).	201, 200, 401, 403, 404, 409, 422
GET	/api/v1/admin/asignaciones	ADMIN	Lista asignaciones médico-paciente activas o históricas para auditoría operativa.	200, 401, 403




4. Esquemas Pydantic Principales
A continuación se definen los contratos base alineados con los rangos de DOC-202 (80-300, 40-200, 30-250), la coherencia de presión (sistolica > diastolica) y el modelo de DOC-400:
Python

from datetime import datetime, date
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, model_validator

RolUsuario = Literal["PACIENTE", "MEDICO", "ADMIN"]
EstadoClinico = Literal["VERDE", "AMARILLO", "ROJO"]
PeriodoGrafica = Literal["7d", "30d", "90d", "all"]


# --- Autenticación y Cuenta ---
class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    rol: RolUsuario
    nombre_completo: str


class CambioPasswordRequest(BaseModel):
    password_actual: str = Field(..., min_length=1)
    password_nueva: str = Field(..., min_length=8, max_length=128)
    password_confirmacion: str = Field(..., min_length=8, max_length=128)

    @model_validator(mode="after")
    def validar_coincidencia(self) -> "CambioPasswordRequest":
        if self.password_nueva != self.password_confirmacion:
            raise ValueError("La nueva contraseña y su confirmación no coinciden.")
        return self


# --- Lecturas ---
class LecturaCreate(BaseModel):
    sistolica: int = Field(..., ge=80, le=300)
    diastolica: int = Field(..., ge=40, le=200)
    pulso: int = Field(..., ge=30, le=250)
    fecha_hora: Optional[datetime] = None
    comentarios: Optional[str] = Field(default=None, max_length=500)

    @model_validator(mode="after")
    def validar_presion_coherente(self) -> "LecturaCreate":
        if self.sistolica <= self.diastolica:
            raise ValueError("La presión sistólica debe ser mayor que la diastólica.")
        return self


class LecturaResponse(BaseModel):
    id: int
    paciente_id: int
    fecha_hora: datetime
    creado_en: datetime
    sistolica: int
    diastolica: int
    pulso: int
    estado: EstadoClinico
    comentarios: Optional[str] = None
    origen: str


# --- Dashboard, Alertas y Umbrales ---
class ResumenEstadosResponse(BaseModel):
    total_pacientes: int
    verdes: int
    amarillos: int
    rojos: int


class UmbralesConfig(BaseModel):
    sistolica_amarilla: int = Field(default=130, ge=80, le=299)
    sistolica_roja: int = Field(default=180, ge=81, le=300)
    diastolica_amarilla: int = Field(default=85, ge=40, le=199)
    diastolica_roja: int = Field(default=110, ge=41, le=200)
    pulso_amarillo_max: int = Field(default=100, ge=30, le=249)
    pulso_rojo_max: int = Field(default=120, ge=31, le=250)

    @model_validator(mode="after")
    def validar_orden_umbrales(self) -> "UmbralesConfig":
        if self.sistolica_amarilla >= self.sistolica_roja:
            raise ValueError("El umbral sistólico rojo debe ser mayor que el amarillo.")
        if self.diastolica_amarilla >= self.diastolica_roja:
            raise ValueError("El umbral diastólico rojo debe ser mayor que el amarillo.")
        if self.pulso_amarillo_max >= self.pulso_rojo_max:
            raise ValueError("El umbral de pulso rojo debe ser mayor que el amarillo.")
        return self


# --- Administración ---
class CrearPacienteRequest(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    apellidos: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    fecha_nacimiento: Optional[date] = None
    sexo: Optional[str] = Field(default=None, max_length=20)
    telefono: Optional[str] = Field(default=None, max_length=50)
    observaciones: Optional[str] = None


class CrearMedicoRequest(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    apellidos: str = Field(..., min_length=1, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    especialidad: Optional[str] = Field(default=None, max_length=120)
    cedula_profesional: Optional[str] = Field(default=None, max_length=60)
    telefono: Optional[str] = Field(default=None, max_length=50)


class AsignacionCreateRequest(BaseModel):
    medico_id: int = Field(..., gt=0)
    paciente_id: int = Field(..., gt=0)

5. Reglas Clave de Implementación en FastAPI
    • Cálculo de estado en LecturaService: Al crear o consultar una lectura, el servicio evalúa sistolica, diastolica y pulso contra los umbrales vigentes y devuelve VERDE, AMARILLO o ROJO sin duplicar fórmulas en la PWA ni en el frontend médico.
    • Fecha y hora de medición vs. registro: Si el paciente no envía fecha_hora, el servicio asigna la hora actual (UTC o zona horaria configurada) y siempre registra creado_en en el servidor para trazabilidad (CU-301 y DOC-400).
    • Auditoría en audit_log: Eventos sensibles como login fallido, creación de médicos/pacientes, asignación de pacientes y cambios de umbrales pueden registrarse desde services/ o middleware.
