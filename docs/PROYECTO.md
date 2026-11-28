# ÍNDICE MAESTRO DE DOCUMENTACIÓN

## 00 - GESTIÓN DEL PROYECTO

### DOC-000
Visión del Proyecto

### DOC-001, 
Chuleta Maestra del Proyecto

### DOC-002
Roadmap de Desarrollo

### DOC-003
Registro de Decisiones Técnicas (ADR)

### DOC-004
Bitácora del Proyecto
---
# 01 - ANÁLISIS FUNCIONAL

### DOC-100
Documento de Requisitos del Producto (PRD)

### DOC-101
Historias de Usuario

### DOC-102
Casos de Uso

### DOC-103
Reglas de Negocio

### DOC-104
Flujo Operativo Médico-Paciente
-------------------------------------------------------------------------------------

# 02 - EXPERIENCIA DE USUARIO (UX)

### DOC-200
Perfil de Usuarios

### DOC-201
Principios de Diseño

### DOC-202
Wireframes de Paciente

### DOC-203
Wireframes de Médico


### DOC-204
Mapa de Navegación

### DOC-205
Manual de Diseño para Adultos Mayores
-------------------------------------------------------------------------------------
# 03 – ARQUITECTURA

### DOC-300
Arquitectura General del Sistema

### DOC-301
Arquitectura Backend

### DOC-302
Arquitectura Frontend

### DOC-303
Arquitectura de Base de Datos

### DOC-304
Arquitectura de Seguridad

### DOC-305
Arquitectura de Despliegue
-------------------------------------------------------------------------------------
# 04 - BASE DE DATOS

### DOC-400
Modelo Entidad Relación (ERD)

### DOC-401
Diccionario de Datos

### DOC-402
Modelo Físico PostgreSQL

### DOC-403
Migraciones
-------------------------------------------------------------------------------------
# 05 – API

### DOC-500
Diseño de API REST

### DOC-501
Autenticación


### DOC-502
API de Pacientes

### DOC-503
API de Médicos

### DOC-504
API de Lecturas

### DOC-505
API de Administración

### DOC-506
Códigos de Error
-------------------------------------------------------------------------------------
# 06 - FRONTEND PACIENTE

### DOC-600
Especificación Funcional

### DOC-601
Pantalla de Login

### DOC-602
Pantalla Principal

### DOC-603
Pantalla Historial

### DOC-604
Pantalla Gráficas

### DOC-605
Configuración de Cuenta
-------------------------------------------------------------------------------------
# 07 - PORTAL MÉDICO

### DOC-700
Especificación Funcional

### DOC-701
Dashboard Principal

### DOC-702
Listado de Pacientes

### DOC-703
Detalle de Paciente

### DOC-704
Gráficas Clínicas

### DOC-705
Configuración de Alertas
-------------------------------------------------------------------------------------
# 08 – SEGURIDAD

### DOC-800
Control de Accesos

### DOC-801
Política de Contraseñas

### DOC-802
Protección de Datos Médicos

### DOC-803
Auditoría y Trazabilidad
-------------------------------------------------------------------------------------
# 09 – PRUEBAS

### DOC-900
Plan de Pruebas

### DOC-901
Pruebas Unitarias

### DOC-902
Pruebas de Integración

### DOC-903
Pruebas de Usuario

### DOC-904
Pruebas de Carga
-------------------------------------------------------------------------------------
# 10 – OPERACIÓN

### DOC-1000
Manual de Instalación

### DOC-1001
Manual de Despliegue

### DOC-1002
Manual de Administración


### DOC-1003
Respaldo y Recuperación

### DOC-1004
Monitoreo y Mantenimiento
-------------------------------------------------------------------------------------
# DOCUMENTOS Y ARCHIVOS ACTUALES

Los títulos siguientes describen el contenido. Algunos nombres de archivo no coinciden con el título DOC; se conservan para no romper referencias existentes.

| Documento | Archivo actual | Estado indicado en el archivo |
|---|---|---|
| DOC-001 - Chuleta Maestra | `DOC-001 - CHULETA MAESTRA.md` | Fase de análisis y diseño |
| DOC-100 - Requisitos del Producto | `DOC-100-REQUISITOS.md` | Sin estado indicado |
| DOC-101 - Historias de Usuario | `DOC-101-HISTORIA-USUARIOS.md` | Sin estado indicado |
| DOC-102 - Casos de Uso | `DOC-102-CASOS-DE-USO.md` | Aprobado |
| DOC-202 - Wireframes de Paciente | `DOC-202-ARQUITECTURA.md` | Aprobado |
| DOC-203 - Wireframes de Médico | `DOC-203-Wireframes-Funcionales-Portal Médico` | Aprobado funcionalmente; umbrales por validar clínicamente |
| DOC-300 - Arquitectura General | `DOC-300-BACKEND.md` | Aprobado |
| DOC-301 - Arquitectura Backend | `DOC-301-BackendFastAPI` | Aprobado |
| DOC-302 - Arquitectura Frontend | `DOC-302-FrontEnd` | Aprobado por el responsable del proyecto |
| DOC-400 - Modelo de Datos | `DOC-400-ModeloDeDatos.md` | Aprobado; protocolo inicial validado por el responsable médico |
| DOC-500 - Diseño de API REST | `DOC-500-BASE-DATOS.md` | Aprobado por el responsable del proyecto |
| Memorándum técnico | `MEMORANDUM.md` | Sin estado indicado |
| Memoria del proyecto | `MEMORIA-PROYECTO.md` | Fuente histórica de decisiones |
| Roadmap | `ROADMAP.md` | Propuesta de fases; pendiente de aprobación |

Antes de crear un documento adicional, comprueba si el tema ya está cubierto en alguno de estos archivos y actualiza el inventario cuando cambie.
-------------------------------------------------------------------------------------
# ORDEN RECOMENDADO DE CREACIÓN
1. DOC-102 Casos de Uso
2. DOC-202 Wireframes Paciente
3. DOC-203 Wireframes Médico
4. DOC-300 Arquitectura General
5. DOC-400 Modelo Entidad Relación
6. DOC-500 Diseño de API
7. DOC-600 Frontend Paciente
8. DOC-700 Portal Médico
9. DOC-900 Plan de Pruebas
Solo después de completar estos documentos comenzará el desarrollo.
