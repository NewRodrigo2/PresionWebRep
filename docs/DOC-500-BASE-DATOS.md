DOC-500 — Diseño de API REST (FastAPI)
Versión: 1.0

Estado: Aprobado por el responsable del proyecto.

Proyecto: Monitor de Presión Arterial para Seguimiento Médico

Base documental: DOC-102, DOC-202, DOC-203, DOC-301 y DOC-400

1. Objetivo y Principios de la API
Definir el contrato REST del backend monolítico modular en FastAPI consumido por la PWA del paciente y el portal web del médico (y por las tareas administrativas del rol ADMIN), respetando las reglas de DOC-301 y DOC-400:

    • Un solo backend REST sobre HTTPS: Rutas versionadas bajo /api/v1 con autenticación JWT (Authorization: Bearer <token>) y control por rol (PACIENTE, MEDICO, ADMIN). El principal puede modificar umbrales por relación aceptada mediante token; todo médico activo dado de alta puede consultar las cifras de cualquier paciente dado de alta.
    • Separación de capas: Los routers en app/api/ reciben y serializan datos mediante esquemas Pydantic (app/schemas/), delegan la lógica de negocio y el cálculo de estados (VERDE, AMARILLO, ROJO) a app/services/, y acceden a PostgreSQL mediante app/repositories/.
    • Formato uniforme de errores: Todas las respuestas de error siguen una estructura homogénea para facilitar el manejo en la PWA y en el portal médico.
2. Convenciones Generales
2.1 Autenticación y Autorización
    • Salvo las rutas públicas de login y activación WebAuthn, todos los endpoints requieren un JWT válido en Authorization: Bearer <access_token>. Las respuestas de WebAuthn están ligadas a desafíos de corta duración, uso único y origen esperado.
    • El token incluye sub (ID de usuario), rol (PACIENTE, MEDICO, ADMIN) y exp.
    • Un PACIENTE solo puede consultar o registrar sus propias lecturas y ver su propio perfil/gráficas. Inicia sesión con passkey WebAuthn; la passkey y el token reutilizable para elegir al médico principal son credenciales distintas.
    • Un MEDICO activo dado de alta por ADMIN puede consultar las cifras de cualquier paciente dado de alta.
    • Solo el médico principal vigente, elegido por el paciente mediante token, puede modificar los umbrales de presión compartidos.
    • ADMIN gestiona altas, solicitudes y reactivación de tokens; no elige al médico principal. El paciente solicita la reactivación de su propio token revocado; ADMIN activa el mismo token y reinicia su vigencia por 12 meses.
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
    • 201 Created: Recurso creado (lectura registrada, usuario creado).
    • 400 Bad Request: Regla de negocio inválida o solicitud mal formada.
    • 401 Unauthorized: Token ausente, inválido o expirado, o credenciales incorrectas en login.
    • 403 Forbidden: El rol no autoriza la acción solicitada o el médico que intenta modificar umbrales no es el médico principal vigente.
    • 404 Not Found: Recurso inexistente o no accesible para el usuario actual.
    • 409 Conflict: Conflicto de unicidad (por ejemplo, correo duplicado o asignación duplicada).
    • 422 Unprocessable Entity: Error de validación de tipos o rangos en esquemas Pydantic.
    • 429 Too Many Requests: Se superó un límite de frecuencia; la respuesta incluye Retry-After.
    • 500 Internal Server Error: Error inesperado del servidor o base de datos.
3. Catálogo de Endpoints Principales (/api/v1)
3.1 Autenticación y Cuenta (CU-001, CU-101, P-001, P-007, P-008, M-001, M-009, M-010)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/auth/login	Público	Autentica cuentas MEDICO y ADMIN por email y password y devuelve JWT + datos básicos del usuario. No se usa para PACIENTE.	200, 401, 422, 429
POST	/api/v1/auth/step-up	ADMIN	Reautentica con contraseña y emite JWT de cinco minutos para reactivación de tokens (Decisión 036).	200, 401, 403, 422, 429
POST	/api/v1/paciente/auth/passkey/opciones	Público	Inicia autenticación WebAuthn del paciente y devuelve opciones/desafío de un solo uso.	200, 400, 429
POST	/api/v1/paciente/auth/passkey/verificar	Público	Verifica la respuesta WebAuthn contra el desafío y emite JWT PACIENTE.	200, 401, 422, 429
POST	/api/v1/medico/activaciones-paciente	MEDICO, ADMIN	Después de verificar identidad en consulta, crea activación ALTA para que paciente capture datos y cree passkey; QR/código de un solo uso válido 10 minutos.	201, 401, 403, 422, 429
POST	/api/v1/medico/pacientes/{paciente_id}/activaciones-passkey	MEDICO, ADMIN	Después de verificar presencialmente identidad, crea activación RECUPERACION para volver a registrar passkey; un solo uso, válida 10 minutos.	201, 401, 403, 404, 429
POST	/api/v1/paciente/activaciones-passkey/opciones	Público	Genera opciones WebAuthn para una activación válida.	200, 400, 429
POST	/api/v1/paciente/activaciones-passkey/completar	Público	Consume activación. En ALTA crea usuario/paciente con sus datos generales y passkey y emite sesión (201); en RECUPERACION registra passkey nueva, revoca las anteriores al completar y emite sesión (200).	200, 201, 400, 401, 409, 422, 429
POST	/api/v1/admin/pacientes/{paciente_id}/token-seleccion	ADMIN	Genera el token reusable de selección principal para paciente registrado y entrega su secreto solo en esta respuesta; inicia vigencia de 12 meses.	201, 401, 403, 404, 409
POST	/api/v1/paciente/auth/passkey/cerrar-sesion	PACIENTE	Invalida la sesión actual del paciente.	204, 401
GET	/api/v1/auth/me	PACIENTE, MEDICO, ADMIN	Obtiene el perfil del usuario autenticado (y datos específicos de paciente o médico).	200, 401
POST	/api/v1/auth/change-password	MEDICO, ADMIN	Cambia la contraseña validando la actual, longitud mínima de 8 caracteres y coincidencia. No aplica a PACIENTE.	200, 400, 401, 403, 422

Política inicial de frecuencia (Decisión 037): los límites usan buckets de tokens persistidos en PostgreSQL, con HMAC para no guardar correos, códigos de activación ni credenciales en claro. `/auth/login` y `/auth/step-up` permiten 20 solicitudes por origen con recarga de una cada 15 segundos; adicionalmente permiten 5 por combinación cuenta/origen con recarga de una cada 180 segundos. Las opciones de autenticación passkey permiten 10 por origen con recarga de una cada 30 segundos; la verificación permite 20 por origen con la misma recarga y 5 por combinación credencial/origen con recarga de una cada 180 segundos. El personal puede emitir 30 activaciones por hora (recarga de una cada 120 segundos); recuperación permite 3 por paciente en 24 horas (recarga de una cada 8 horas). Las opciones de registro permiten 10 por origen cada cinco minutos y 10 por activación cada diez minutos; completar permite 10 por origen cada cinco minutos y 5 por código de activación cada diez minutos. Las solicitudes excedentes responden 429 con `Retry-After`. El desafío WebAuthn se consume al completar correctamente o tras un fallo terminal.

Acceso de PACIENTE: el paciente no tiene contraseña. En ALTA, MEDICO o ADMIN inicia en consulta una activación temporal antes de que exista la cuenta; al completarla, el paciente captura sus datos generales y crea passkey y perfil en una transacción. Antes de completar el alta y habilitar el uso de la plataforma, el paciente debe aceptar electrónicamente el aviso de privacidad mediante una casilla; no se captura firma física. La evidencia debe incluir aceptación y fecha-hora. El sistema emite sesión para registrar la primera lectura en consulta. ADMIN genera el token de selección después del alta del paciente por la ruta específica. La recuperación requiere que MEDICO o ADMIN verifique presencialmente la identidad y emita una activación RECUPERACION; al completarse, se revocan las credenciales anteriores. El backend nunca recibe ni almacena biometría o clave privada; valida pruebas WebAuthn conforme a la [Recomendación W3C WebAuthn](https://www.w3.org/TR/webauthn-3/). MEDICO y ADMIN conservan login y cambio de contraseña existentes.

Activación de passkey: POST /api/v1/medico/activaciones-paciente crea una activación ALTA; POST /api/v1/medico/pacientes/{paciente_id}/activaciones-passkey crea una RECUPERACION. Ambas requieren MEDICO o ADMIN activo, verificación presencial, código aleatorio de un solo uso con vigencia de 10 minutos y entrega como QR/enlace. El código se almacena como hash, no aparece en audit_log y nunca es el token de selección del médico principal. En ALTA, completar el enlace crea cuenta, perfil y credencial; en RECUPERACION, la credencial anterior sigue vigente hasta completar correctamente la nueva inscripción; después se revocan las passkeys previas y se audita la recuperación.

El paciente solicita selección/cambio de médico presentando su token reutilizable durante la consulta. MEDICO autenticado usa POST /api/v1/medico/me/selecciones-medico-principal con `{token}`. El backend valida estado ACTIVO y vencimiento, obtiene el paciente a partir del token y actualiza atómicamente la relación vigente, cerrando la anterior y creando la nueva. ADMIN no puede invocar esta operación. Se audita actor, paciente, relación anterior/nueva, resultado y hora UTC; nunca se copia el secreto del token a logs. Un token inválido, revocado o vencido no cambia la relación y devuelve un error genérico que no revela si existe una cuenta.
3.2 Lecturas, Historial y Gráficas del Paciente (CU-002 a CU-004, CU-301 a CU-303, P-002 a P-006)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/lecturas	PACIENTE	Registra una lectura manual (sistolica, diastolica, pulso, zona_horaria_registro y comentarios opcionales). El cliente envía la zona local IANA de captura, pero no una fecha/hora elegida; el servidor asigna fecha_hora y la base creado_en en UTC. Devuelve SIN_CLASIFICAR si no hay umbrales.	201, 400, 401, 403, 422
GET	/api/v1/lecturas/me	PACIENTE	Lista el historial del paciente autenticado. Soporta dias (7, 30, 90 o vacío para todo), limit y offset.	200, 401, 403
GET	/api/v1/lecturas/me/{lectura_id}	PACIENTE	Obtiene el detalle de una lectura propia (P-005) con el estado guardado al registrarla.	200, 401, 403, 404
GET	/api/v1/lecturas/me/graficas	PACIENTE	Devuelve series ordenadas cronológicamente (sistolica, diastolica, pulso, fecha_hora, estado) para periodo (7d, 30d, 90d, all).	200, 401, 403, 422

Inmutabilidad de lecturas: esta API solo crea lecturas mediante POST y las consulta mediante GET. No se definen rutas PUT, PATCH o DELETE ni acciones de edición/borrado en la PWA o los portales. La restricción aplica a PACIENTE, MEDICO y ADMIN. Si una captura tiene un error, el paciente registra otra lectura; la original permanece en el historial.

Alta activa de seguimiento: médico y paciente acuerdan en consulta usar la plataforma; si aceptan, el paciente registra ahí su primera lectura. El alta activa del paciente se completa con esa lectura, por lo que un paciente sin lecturas corresponde a un ingreso incompleto y no aparece como paciente activo del portal.

3.3 Dashboard, Alertas, Pacientes y Umbrales del Médico (CU-102 a CU-106, M-002 a M-008)
Método	Ruta	Rol	Descripción	Códigos HTTP
GET	/api/v1/medico/dashboard	MEDICO	Retorna conteos (total_pacientes, verdes, amarillos, rojos, sin_clasificar) y pacientes prioritarios en alerta (M-002).	200, 401, 403
GET	/api/v1/medico/pacientes	MEDICO	Devuelve una lista de PacienteMedicoResponse: nombre_completo, cifras/estado de la última lectura e identificación por paciente_id. Soporta búsqueda por nombre, filtro por estado (VERDE, AMARILLO, ROJO, SIN_CLASIFICAR) y sin_lecturas_horas (72 horas por defecto). No entrega otros datos de ficha (Decisión 034).	200, 401, 403
GET	/api/v1/medico/pacientes/{paciente_id}	MEDICO	Devuelve PacienteMedicoResponse: nombre_completo, cifras/estado de la última lectura e identificación por paciente_id (M-004); no expone otros datos de ficha (Decisión 034).	200, 401, 403, 404
GET	/api/v1/medico/pacientes/{paciente_id}/lecturas	MEDICO	Consulta el historial completo o filtrado por dias (7, 30, 90 o todo) de cualquier paciente dado de alta (M-005).	200, 401, 403, 404
GET	/api/v1/medico/pacientes/{paciente_id}/graficas	MEDICO	Obtiene series temporales y umbrales activos para graficar evolución del paciente (M-006).	200, 401, 403, 404
GET	/api/v1/medico/alertas	MEDICO	Lista pacientes en estado AMARILLO o ROJO (M-007). Soporta gravedad (TODAS, ROJA, AMARILLA).	200, 401, 403
GET	/api/v1/medico/pacientes/{paciente_id}/umbrales	MEDICO	Consulta la configuración compartida de cualquier paciente dado de alta. Devuelve 200 con configurada=false y umbrales=null si aún no existe.	200, 401, 403, 404
PUT	/api/v1/medico/pacientes/{paciente_id}/umbrales	MEDICO	Crea o actualiza la configuración compartida de presión y el límite de pulso (<50 = ROJO inicialmente). Solo el médico principal vigente, elegido por el paciente mediante token, puede modificarla (CU-106, M-008).	200, 400, 401, 403, 404, 422
POST	/api/v1/medico/me/selecciones-medico-principal	MEDICO	El médico activo registra el token que el paciente le presenta en consulta. El backend valida vigencia/estado y cambia atómicamente la relación principal del paciente; token separado del login.	200, 400, 401, 403, 404, 409, 422
3.4 Gestión Operativa del Administrador (CU-201 a CU-202)
Método	Ruta	Rol	Descripción	Códigos HTTP
POST	/api/v1/admin/medicos	ADMIN	Crea usuario con rol MEDICO y su registro en medicos (CU-201).	201, 400, 401, 403, 409, 422
POST	/api/v1/admin/pacientes	ADMIN	Registra el alta asistida de un paciente cuando ADMIN captura sus datos y genera el token inicial; no crea contraseña. Para el alta iniciada por el paciente se usa la activación passkey y, después, POST /api/v1/admin/pacientes/{paciente_id}/token-seleccion.	201, 400, 401, 403, 409, 422
GET	/api/v1/admin/asignaciones	ADMIN	Lista relaciones vigentes e históricas de médico principal para auditoría operativa; ADMIN no puede establecerlas.	200, 401, 403

En el primer ingreso iniciado por el paciente, la activación de passkey ocurre primero; luego captura sus datos generales y queda registrado sin contraseña. ADMIN genera después el token de selección; el secreto se entrega al paciente por un canal presencial seguro y no se vuelve a mostrar en el portal. Su vigencia es de 12 meses y puede reutilizarse. El paciente presenta ese token al médico elegido; solo un MEDICO autenticado puede registrarlo mediante la ruta anterior. ADMIN no designa al principal. El token de selección no sirve para autenticar al paciente. Si está revocado, el paciente solicita su reactivación desde la PWA autenticada con passkey; ADMIN reactiva el mismo token por otros 12 meses. La app muestra “Solicitud enviada” y luego “Token nuevo disponible”.




3.5 Contrato de solicitudes y reactivación de token

| Método | Ruta | Rol | Función y respuesta |
|---|---|---|---|
| POST | `/api/v1/paciente/me/solicitudes-reactivacion-token` | PACIENTE | Crea una solicitud propia. El paciente se identifica por JWT; no se acepta `paciente_id` en el cuerpo. Devuelve 201 y `{id, estado: "PENDIENTE", solicitada_en}`. Si ya hay una pendiente, devuelve 200 con esa misma solicitud. Si el token no está revocado, responde 409 `TOKEN_NO_REVOCADO`. |
| GET | `/api/v1/paciente/me/solicitudes-reactivacion-token/actual` | PACIENTE | Devuelve la solicitud más reciente propia y estado/vencimiento del token. Si no hay solicitud, devuelve `{solicitud: null, estado_token: ...}`. El paciente solo consulta su propia información. |
| GET | `/api/v1/admin/solicitudes-token?estado=pendiente` | ADMIN | Lista paginada con ID de solicitud, datos mínimos de identificación del paciente, fecha de solicitud y estado del token. No devuelve el valor secreto. |
| POST | `/api/v1/admin/solicitudes-token/{solicitud_id}/reactivar` | ADMIN | Requiere autenticación reforzada reciente. En una transacción valida solicitud pendiente y token revocado, activa el mismo token, fija vencimiento a 12 meses desde la reactivación y resuelve la solicitud. Devuelve `{id, estado: "RESUELTA", token_estado: "ACTIVO", reactivado_en, vence_en}`. |

Errores de reactivación: `401` sin autenticación válida; `403` sin rol ADMIN o sin autenticación reforzada; `404` solicitud inexistente; `409 SOLICITUD_NO_PENDIENTE` si ya se atendió y `409 TOKEN_NO_REVOCADO` si el token ya no está revocado. La reactivación y el cierre de la solicitud deben confirmarse en la misma transacción. Las comprobaciones de permisos se realizan en cada endpoint y objeto.

Estados de interfaz: la PWA muestra “Solicitud enviada” mientras la solicitud está pendiente. Una vez activado el token existente, muestra “Token nuevo disponible”; la etiqueta confirma su disponibilidad y no implica emitir un valor nuevo.

3.6 Permisos y auditoría del token

Alcance del producto: PresionWeb es una herramienta externa de consulta y una extensión del equipo físico de medición de presión arterial. No es el expediente clínico del médico ni sustituye su sistema de registro; el profesional conserva su expediente en su propio sistema. Esta definición de producto no resuelve por sí sola las obligaciones de privacidad, protección y conservación aplicables a los datos de salud que PresionWeb sí trata.

| Acción | PACIENTE | MEDICO | ADMIN |
|---|---|---|---|
| Crear solicitud | Solo propia | No | No |
| Consultar estado | Solo propio | No | No |
| Ver solicitudes pendientes | No | No | Sí, datos mínimos |
| Reactivar y resolver | No | No | Sí, con autenticación reforzada reciente |
| Leer auditoría | No | No | No desde la interfaz de tokens; solo personal operativo autorizado |

El alcance de `audit_log` cubre estas categorías:

| Categoría | Eventos a registrar | Plazo inicial |
|---|---|---|
| Seguridad | Inicio de sesión exitoso/fallido, autenticación reforzada y denegaciones generales de permisos | 12 meses desde la creación; eventos asociados a paciente sujetos a revisión legal |
| Administración | Alta, baja o cambio de estado de una cuenta de paciente, médico o ADMIN | Revisión legal pendiente para auditoría vinculada al paciente; eventos administrativos generales, 12 meses |
| Relación clínica | Cambio de médico principal, activación/recuperación/revocación de passkey asociada a paciente | Revisión legal antes de producción |
| Umbrales | Creación o cambio de configuración por el médico principal | Revisión legal antes de producción |
| Lecturas | Registro de una lectura y acceso de un médico al historial, gráficas o detalle de un paciente | Datos clínicos: cinco años después de la baja del paciente (Decisión 045); conservación del evento de acceso en auditoría, pendiente de definición |
| Tokens | Solicitud, reintento idempotente, reactivación, revocación y fallos/resultados | 5 años desde la creación |

Cada evento guarda como mínimo actor y rol, paciente afectado cuando aplique, recurso/acción, resultado, fecha-hora UTC y `correlation_id`. Puede incluir IDs de relación/configuración/lectura y vencimiento anterior/nuevo para reactivaciones. No copia cifras clínicas ni valores de umbrales; tampoco registra el token secreto, contraseñas, JWT/sesiones o encabezados de autorización. Los registros son append-only y de solo lectura para personal operativo autorizado; no se exponen en interfaces de paciente, médico o ADMIN. El responsable informa que los alcances legales generales fueron validados por abogado. El procedimiento operativo para atender derechos ARCO y la retención de eventos de acceso asociados a pacientes siguen pendientes. Los datos clínicos se conservan cinco años tras la baja (Decisión 045). La identidad/contacto del responsable está definida en la Decisión 044; falta elegir el proveedor de alojamiento antes de publicar el aviso. La clasificación de PresionWeb como producto externo al expediente clínico no determina por sí sola sus obligaciones de protección y conservación. Referencias de contexto: [NOM-004-SSA3-2012](https://www.dof.gob.mx/nota_detalle.php?codigo=5272787&fecha=15/10/2012) y [LFPDPPP](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf).

4. Esquemas Pydantic Principales
A continuación se definen los contratos base alineados con los rangos de DOC-202 (80-300, 40-200, 30-250), la coherencia de presión (sistolica > diastolica) y el modelo de DOC-400:
Python

from datetime import datetime, date
from typing import Literal, Optional
from pydantic import BaseModel, EmailStr, Field, model_validator

RolUsuario = Literal["PACIENTE", "MEDICO", "ADMIN"]
EstadoLectura = Literal["VERDE", "AMARILLO", "ROJO", "SIN_CLASIFICAR"]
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
    zona_horaria_registro: str  # Identificador IANA local; no acepta fecha/hora del paciente.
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
    zona_horaria_registro: str
    sistolica: int
    diastolica: int
    pulso: int
    estado: EstadoLectura
    comentarios: Optional[str] = None
    origen: str


# --- Dashboard, Alertas y Umbrales ---
class ResumenEstadosResponse(BaseModel):
    total_pacientes: int
    verdes: int
    amarillos: int
    rojos: int
    sin_clasificar: int


class UmbralesConfig(BaseModel):
    # Configuración inicial compartida por paciente según el protocolo aprobado
    # elegido por el responsable; sistólica aislada con diastólica <90:
    # exactamente 140 amarillo y >140 rojo (Decisión 033).
    # Única regla inicial de pulso: valores menores al límite son ROJOS.
    # Límite inicial 50, compartido por paciente y editable solo por el principal.
    # No hay otros colores definidos para pulso.
    sistolica_amarilla: int
    sistolica_roja: int
    diastolica_amarilla: int
    diastolica_roja: int
    sistolica_aislada_roja_desde: int = 141
    pulso_rojo_menor_que: int = 50


class ConfiguracionUmbralesResponse(BaseModel):
    paciente_id: int
    configurada: bool
    umbrales: Optional[UmbralesConfig] = None


class PacienteMedicoResponse(BaseModel):
    paciente_id: int
    nombre_completo: str
    ultima_lectura: LecturaResponse
    estado: EstadoLectura
    # No incluir otros datos de ficha en la consulta universal (Decisión 034).


# --- Administración ---
class CrearPacienteRequest(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=100)
    apellidos: str = Field(..., min_length=1, max_length=150)
    email: EmailStr | None = None  # Opcional para PACIENTE (Decisión 039)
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


class SeleccionMedicoPrincipalRequest(BaseModel):
    token: str = Field(..., min_length=1)


# MEDICO autenticado registra el token que presenta el paciente en consulta;
# ADMIN no crea ni modifica esta relación.

```python
class SolicitudReactivacionTokenResponse(BaseModel):
    id: int
    estado: Literal["PENDIENTE", "RESUELTA"]
    solicitada_en: datetime
    resuelta_en: Optional[datetime] = None


class EstadoSolicitudTokenPacienteResponse(BaseModel):
    solicitud: Optional[SolicitudReactivacionTokenResponse] = None
    estado_token: Literal["ACTIVO", "REVOCADO", "VENCIDO"]
    vence_en: Optional[datetime] = None


class ReactivarTokenResponse(BaseModel):
    id: int
    estado: Literal["RESUELTA"]
    token_estado: Literal["ACTIVO"]
    reactivado_en: datetime
    vence_en: datetime
```

5. Reglas Clave de Implementación en FastAPI
    • Cálculo de estado en LecturaService: Si el paciente no tiene umbrales configurados, la lectura se guarda con estado SIN_CLASIFICAR y no genera alerta. Si presión o pulso es ROJO, el estado general es ROJO; un pulso ≥50 no cambia por sí solo el color de presión. El estado se persiste en `lecturas.estado` al crear el registro y no se recalcula aunque cambien posteriormente los umbrales. El protocolo inicial cuenta con validación del responsable médico del proyecto (Decisión 032); cualquier observación posterior de colegas se evaluará al recibirse.
    • Fecha y hora: Se conservan ambas marcas. fecha_hora es el instante de registro asignado por el servidor y almacenado en UTC; creado_en es la marca técnica UTC de creación de la fila. La PWA envía únicamente zona_horaria_registro (identificador IANA de la zona local configurada al capturar), que se conserva para presentar históricamente la hora local. El paciente no puede enviar una hora pasada ni modificar las marcas de tiempo.
    • Auditoría en audit_log: Aplicar las categorías y campos de la sección 3.6: seguridad, administración, relación clínica, cambios de umbrales, creación/acceso a lecturas y ciclo de vida de tokens. No copiar datos clínicos ni registrar secretos. La lectura queda restringida a personal operativo autorizado. Retención: tokens, cinco años; seguridad general, doce meses; auditoría de datos de salud de esta plataforma externa, plazo por definir con revisión legal/privacidad antes de producción.
