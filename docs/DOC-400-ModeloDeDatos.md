# DOC-400
# Modelo de Datos y Diseño de Base de Datos
Versión: 1.0
Estado: Aprobado por el responsable del proyecto. El protocolo inicial cuenta con validación médica (Decisión 032); las observaciones posteriores de colegas se evaluarán como cambios.
---
# Objetivo
Definir la estructura de datos del sistema, incluyendo:
- Entidades.
- Relaciones.
- Reglas de integridad.
- Modelo lógico.
- Modelo físico inicial para PostgreSQL.

Este documento servirá como base para:
- SQLAlchemy Models.
- Migraciones Alembic.
- API REST.
- Validaciones de negocio.
---
# Principios de Diseño
## Simplicidad
El modelo debe ser fácil de entender y mantener.
---
## Integridad
Las relaciones deben evitar datos huérfanos.
---
## Escalabilidad
Debe soportar:
- Miles de lecturas.
- Cientos de pacientes.
- Múltiples médicos.
---
## Trazabilidad
Toda lectura debe poder asociarse a:
- Un paciente.
- Una fecha.
- Una hora.
---
# Diagrama Conceptual
```text
USUARIO
│
├── PACIENTE
│   ├── LECTURAS
│   └── CONFIGURACIÓN ALERTAS
│
└── MÉDICO
    └── ASIGNACIONES ─── PACIENTE
```
---
# Entidades Principales
## usuarios
Almacena las credenciales y datos comunes.
---
## pacientes
Información específica de pacientes.
---
## medicos
Información específica de médicos.
---
## asignaciones
Relación entre médicos y pacientes.
La relación que identifica al médico principal se establece por decisión del paciente mediante token y puede cambiarse en cualquier momento. ADMIN habilita las cuentas, no elige al principal. Todos los médicos activos dados de alta pueden consultar las cifras/lecturas de cualquier paciente dado de alta; esta regla no amplía por sí sola el acceso a otros datos de la ficha.
---
## lecturas
Registro histórico de presión arterial.
Las filas son inmutables después de su creación. Ningún rol puede actualizarlas o borrarlas; los errores se reflejan únicamente mediante una nueva lectura del paciente.
---
## configuracion_alertas
Configuración compartida por paciente para presión y pulso. Solo el médico principal elegido por el paciente puede modificarla; todos los médicos activos pueden consultar las cifras y esta configuración. La regla inicial de pulso es <50 = ROJO; no hay otros colores definidos para pulso. Si presión o pulso es rojo, el estado general es ROJO; pulso ≥50 no cambia por sí solo el color de presión. El responsable médico del proyecto valida clínicamente el protocolo inicial. Se prevé revisión posterior con colegas; sus observaciones podrán motivar cambios documentados.
---
# Tabla: usuarios
```sql
CREATE TABLE usuarios (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(150) NOT NULL,
    email VARCHAR(255) UNIQUE,
    password_hash VARCHAR(255),
    rol VARCHAR(20) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_usuario_credencial_por_rol CHECK (
        (rol = 'PACIENTE' AND password_hash IS NULL) OR
        (rol IN ('MEDICO', 'ADMIN') AND password_hash IS NOT NULL)
    )
);
-- PACIENTE no tiene contraseña (password_hash NULL). MEDICO y ADMIN conservan
-- contraseña; PACIENTE se autentica con credenciales públicas WebAuthn (passkeys).
-- El email es obligatorio para MEDICO y ADMIN; para PACIENTE es opcional y,
-- cuando se proporciona, debe ser único (Decisión 039).
```

## Credenciales passkey del paciente
La PWA autentica al paciente mediante WebAuthn. La base almacena la credencial pública y su identificador, nunca biometría ni la clave privada del autenticador. La activación se inicia en consulta por MEDICO o ADMIN después de verificar al paciente; el enlace/código de activación vence a los 10 minutos y se usa una sola vez. La recuperación requiere verificación presencial por MEDICO o ADMIN, revoca credenciales anteriores al completar una nueva passkey y deja auditoría.

```sql
CREATE TABLE credenciales_passkey (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL REFERENCES usuarios(id),
    credential_id BYTEA NOT NULL UNIQUE,
    clave_publica BYTEA NOT NULL,
    contador_firmas BIGINT NOT NULL DEFAULT 0,
    nombre_dispositivo VARCHAR(120),
    creada_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ultimo_uso_en TIMESTAMPTZ,
    revocada_en TIMESTAMPTZ
);
```

El servicio/repositorio solo permite asociar credenciales a usuarios con rol PACIENTE. Los desafíos WebAuthn y códigos temporales de activación se conservan en almacenamiento temporal de servidor, con vencimiento y uso único; nunca se guardan en los registros de auditoría.

---
# Restricciones
```text
email único
rol permitido:
- PACIENTE
- MEDICO
- ADMIN
```
---
# Tabla: pacientes
```sql
CREATE TABLE pacientes (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL UNIQUE,
    fecha_nacimiento DATE,
    sexo VARCHAR(20),
    telefono VARCHAR(50),
    observaciones TEXT,
    fecha_registro TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_paciente_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
);
```
---
```sql
CREATE TABLE activaciones_passkey (
    id UUID PRIMARY KEY,
    paciente_id BIGINT REFERENCES pacientes(id),
    codigo_hash VARCHAR(255) NOT NULL,
    proposito VARCHAR(20) NOT NULL CHECK (proposito IN ('ALTA', 'RECUPERACION')),
    iniciada_por BIGINT NOT NULL REFERENCES usuarios(id),
    creada_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    vence_en TIMESTAMPTZ NOT NULL,
    consumida_en TIMESTAMPTZ,
    CONSTRAINT chk_activacion_passkey_vigencia CHECK (vence_en > creada_en),
    CONSTRAINT chk_activacion_passkey_paciente CHECK (
        (proposito = 'ALTA' AND paciente_id IS NULL) OR
        (proposito = 'RECUPERACION' AND paciente_id IS NOT NULL)
    )
);
```

Cada activación dura 10 minutos y solo se consume una vez. En ALTA, paciente_id se asigna después de crear la cuenta y perfil. Para una recuperación, las passkeys previas se revocan únicamente al completar correctamente la inscripción de la nueva credencial.
---
-- Tabla: medicos
CREATE TABLE medicos (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL UNIQUE,
    especialidad VARCHAR(120),
    cedula_profesional VARCHAR(60),
    telefono VARCHAR(50),
    fecha_registro TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_medico_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
);

-- Tabla: asignaciones/relación principal (médico elegido por el paciente con token)
-- ADMIN habilita médicos y pacientes; no elige al principal.
-- En el primer ingreso el paciente captura sus datos; ADMIN genera el token
-- reutilizable para designar al médico principal. No genera contraseña.
-- El paciente inicia sesión con passkey, independiente del token de selección.
-- El token puede reutilizarse. Si se revoca, el paciente solicita un
-- reactivación desde la app; ADMIN recibe la solicitud en el portal y activa el
-- mismo token revocado, reiniciando su vigencia por 12 meses desde la activación.
-- Rutas, permisos y eventos de auditoría se especifican en DOC-500.
CREATE TABLE asignaciones (
    id BIGSERIAL PRIMARY KEY,
    medico_id BIGINT NOT NULL,
    paciente_id BIGINT NOT NULL,
    es_medico_principal BOOLEAN NOT NULL DEFAULT FALSE,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_asignacion TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_asignacion_medico
        FOREIGN KEY (medico_id)
        REFERENCES medicos(id),
    CONSTRAINT fk_asignacion_paciente
        FOREIGN KEY (paciente_id)
        REFERENCES pacientes(id),
    CONSTRAINT uq_asignacion_medico_paciente
        UNIQUE (medico_id, paciente_id)
);

-- Como máximo un médico principal activo por paciente.
CREATE UNIQUE INDEX uq_asignacion_medico_principal_paciente
    ON asignaciones (paciente_id)
    WHERE es_medico_principal = TRUE AND activa = TRUE;

-- Tabla: lecturas
-- Tabla: lecturas (inmutable; no se permiten UPDATE/DELETE desde ningún rol)
CREATE TABLE lecturas (
    id BIGSERIAL PRIMARY KEY,
    paciente_id BIGINT NOT NULL,
    fecha_hora TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    zona_horaria_registro VARCHAR(64) NOT NULL,
    sistolica SMALLINT NOT NULL,
    diastolica SMALLINT NOT NULL,
    pulso SMALLINT NOT NULL,
    estado VARCHAR(20) NOT NULL,
    comentarios TEXT,
    origen VARCHAR(30) NOT NULL DEFAULT 'PWA_MANUAL',
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_lectura_paciente
        FOREIGN KEY (paciente_id)
        REFERENCES pacientes(id),
    CONSTRAINT chk_lectura_sistolica
        CHECK (sistolica BETWEEN 80 AND 300),
    CONSTRAINT chk_lectura_diastolica
        CHECK (diastolica BETWEEN 40 AND 200),
    CONSTRAINT chk_lectura_pulso
        CHECK (pulso BETWEEN 30 AND 250),
    CONSTRAINT chk_lectura_estado
        CHECK (estado IN ('VERDE', 'AMARILLO', 'ROJO', 'SIN_CLASIFICAR')),
    CONSTRAINT chk_lectura_presion_coherente
        CHECK (sistolica > diastolica)
);
-- El servicio debe calcular y proporcionar estado al insertar: SIN_CLASIFICAR
-- cuando falten umbrales; en otro caso, conforme al protocolo vigente. No se
-- recalcula al modificar umbrales. La fila permanece inmutable.
-- fecha_hora es el instante de registro asignado por el servidor y almacenado en UTC.
-- creado_en conserva la marca técnica UTC de inserción; ambas se mantienen.
-- zona_horaria_registro guarda la zona local de captura para presentar históricamente
-- la hora correspondiente al lugar donde el paciente registró la lectura.

-- Tabla: configuracion_alertas (configuración de presión compartida por paciente)
-- Para pacientes nuevos se propone iniciar con el protocolo elegido por el responsable;
-- sistólica aislada con diastólica <90: sistólica exactamente 140 amarillo;
-- sistólica >140 rojo (corte entero inicial: 141; Decisión 033).
-- El pulso tiene un límite ROJO compartido por paciente, modificable solo
-- por su médico principal; el valor inicial es 50 (pulso <50 = ROJO).
CREATE TABLE configuracion_alertas (
    id BIGSERIAL PRIMARY KEY,
    paciente_id BIGINT NOT NULL UNIQUE,
-- Cortes iniciales generales (amarillo/rojo): sistólica 130/140 y diastólica
-- 85/90 mmHg. Para sistólica aislada, prevalece el corte rojo específico.
-- Se prevé revisión posterior con colegas; documentar cualquier cambio aprobado.
    sistolica_amarilla SMALLINT NOT NULL DEFAULT 130,
    sistolica_roja SMALLINT NOT NULL DEFAULT 140,
    diastolica_amarilla SMALLINT NOT NULL DEFAULT 85,
    diastolica_roja SMALLINT NOT NULL DEFAULT 90,
    -- Umbral específico que prevalece sobre el corte sistólico general en aislada.
    sistolica_aislada_roja_desde SMALLINT NOT NULL DEFAULT 141,
    pulso_rojo_menor_que SMALLINT NOT NULL DEFAULT 50,
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_config_alerta_paciente
        FOREIGN KEY (paciente_id)
        REFERENCES pacientes(id)
);

-- Tabla: audit_log (trazabilidad de acciones relevantes)
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT,
    rol_actor VARCHAR(20),
    paciente_id BIGINT,
    solicitud_token_id BIGINT,
    accion VARCHAR(80) NOT NULL,
    recurso_tipo VARCHAR(60),
    recurso_id VARCHAR(100),
    resultado VARCHAR(30) NOT NULL,
    codigo_resultado VARCHAR(80),
    metadatos JSONB NOT NULL DEFAULT '{}'::jsonb,
    correlation_id UUID,
    fecha_hora TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_audit_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id),
    CONSTRAINT fk_audit_paciente
        FOREIGN KEY (paciente_id)
        REFERENCES pacientes(id)
);
-- Retención inicial: auditoría del ciclo de vida de tokens, 5 años desde la
-- creación del evento; logs generales de seguridad, 12 meses. Ver Decisión 023.
-- El plazo de auditoría clínica (accesos/lecturas/configuración) requiere
-- revisión legal antes de producción. No guardar cifras clínicas ni secretos.

-- Solicitudes de reactivación de token (una pendiente por paciente).
CREATE TABLE solicitudes_reactivacion_token (
    id BIGSERIAL PRIMARY KEY,
    paciente_id BIGINT NOT NULL,
    estado VARCHAR(20) NOT NULL DEFAULT 'PENDIENTE',
    solicitada_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resuelta_en TIMESTAMPTZ,
    resuelta_por BIGINT,
    CONSTRAINT fk_solicitud_token_paciente FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
    CONSTRAINT fk_solicitud_token_admin FOREIGN KEY (resuelta_por) REFERENCES usuarios(id),
    CONSTRAINT chk_solicitud_token_estado CHECK (estado IN ('PENDIENTE', 'RESUELTA'))
);
CREATE UNIQUE INDEX uq_solicitud_token_pendiente_paciente
    ON solicitudes_reactivacion_token (paciente_id) WHERE estado = 'PENDIENTE';

-- Token reutilizable del paciente. La misma fila/huella se conserva al reactivar;
-- no se devuelve el secreto al portal ADMIN ni se escribe en logs.
CREATE TABLE tokens_paciente (
    id BIGSERIAL PRIMARY KEY,
    paciente_id BIGINT NOT NULL UNIQUE,
    token_hash VARCHAR(255) NOT NULL,
    estado VARCHAR(20) NOT NULL,
    emitido_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    reactivado_en TIMESTAMPTZ,
    revocado_en TIMESTAMPTZ,
    vence_en TIMESTAMPTZ NOT NULL,
    CONSTRAINT fk_token_paciente FOREIGN KEY (paciente_id) REFERENCES pacientes(id),
    CONSTRAINT chk_token_estado CHECK (estado IN ('ACTIVO', 'REVOCADO', 'VENCIDO'))
);

ALTER TABLE audit_log
    ADD CONSTRAINT fk_audit_solicitud_token
    FOREIGN KEY (solicitud_token_id) REFERENCES solicitudes_reactivacion_token(id);
