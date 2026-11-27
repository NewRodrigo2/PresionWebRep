# DOC-400
# Modelo de Datos y Diseño de Base de Datos
Versión: 1.0
Estado: Aprobado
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
│       │
│       └── LECTURAS
│
└── MÉDICO
        │
        └── CONFIGURACIÓN ALERTAS
MÉDICO
│
└── ASIGNACIONES
        │
        └── PACIENTE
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
---
## lecturas
Registro histórico de presión arterial.
---
## configuracion_alertas
Configuración clínica personalizable.
---
# Tabla: usuarios
```sql
CREATE TABLE usuarios (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    apellidos VARCHAR(150) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    rol VARCHAR(20) NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    fecha_creacion TIMESTAMP NOT NULL DEFAULT NOW()
);
```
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

-- Tabla: asignaciones (relacion N:M entre medicos y pacientes)
CREATE TABLE asignaciones (
    id BIGSERIAL PRIMARY KEY,
    medico_id BIGINT NOT NULL,
    paciente_id BIGINT NOT NULL,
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

-- Tabla: lecturas
CREATE TABLE lecturas (
    id BIGSERIAL PRIMARY KEY,
    paciente_id BIGINT NOT NULL,
    fecha_hora TIMESTAMPTZ NOT NULL,
    sistolica SMALLINT NOT NULL,
    diastolica SMALLINT NOT NULL,
    pulso SMALLINT NOT NULL,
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
    CONSTRAINT chk_lectura_presion_coherente
        CHECK (sistolica > diastolica)
);

-- Tabla: configuracion_alertas (umbrales por medico)
CREATE TABLE configuracion_alertas (
    id BIGSERIAL PRIMARY KEY,
    medico_id BIGINT NOT NULL UNIQUE,
    sistolica_amarilla SMALLINT NOT NULL DEFAULT 130,
    sistolica_roja SMALLINT NOT NULL DEFAULT 180,
    diastolica_amarilla SMALLINT NOT NULL DEFAULT 85,
    diastolica_roja SMALLINT NOT NULL DEFAULT 110,
    pulso_amarillo_max SMALLINT NOT NULL DEFAULT 100,
    pulso_rojo_max SMALLINT NOT NULL DEFAULT 120,
    actualizado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_config_alerta_medico
        FOREIGN KEY (medico_id)
        REFERENCES medicos(id),
    CONSTRAINT chk_umbrales_sistolica_orden
        CHECK (sistolica_amarilla < sistolica_roja),
    CONSTRAINT chk_umbrales_diastolica_orden
        CHECK (diastolica_amarilla < diastolica_roja),
    CONSTRAINT chk_umbrales_pulso_orden
        CHECK (pulso_amarillo_max < pulso_rojo_max)
);

-- Tabla: audit_log (trazabilidad de acciones relevantes)
CREATE TABLE audit_log (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT,
    accion VARCHAR(80) NOT NULL,
    tabla VARCHAR(60) NOT NULL,
    registro_id BIGINT,
    fecha_hora TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ip VARCHAR(45),
    CONSTRAINT fk_audit_usuario
        FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
);
