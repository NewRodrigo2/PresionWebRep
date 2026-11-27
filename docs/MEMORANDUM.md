MEMORÁNDUM TÉCNICO Y DE ALCANCE DE PROYECTO
Para: Grupo de Responsables del Proyecto

De: Análisis Técnico y Funcional del Proyecto

Fecha: 25 de noviembre de 2026

Asunto: Concentrado integral de análisis documental, arquitectura, modelo de datos y propuestas de mejora — Monitor de Presión Arterial para Seguimiento Médico

1. Propósito del Memorándum
Este documento reúne de forma estructurada y completa el análisis realizado sobre la documentación revisada hasta el momento para el Monitor de Presión Arterial para Seguimiento Médico:

    • MEMORIA_PROYECTO.md (Sesión 001 — 2026-11-25)
    • DOC-001 — Chuleta Maestra
    • DOC-100 — Product Requirements Document (PRD)
    • DOC-101 — Historias de Usuario (HU-001 a HU-003, HU-101 a HU-104, HU-201 a HU-203)
    • DOC-102 — Casos de Uso (CU-001 a CU-004, CU-101 a CU-106, CU-201 a CU-203, CU-301 a CU-303)
    • DOC-202 — Wireframes Funcionales: Aplicación Paciente (P-001 a P-008)
    • DOC-203 — Wireframes Funcionales: Portal Médico (M-001 a M-005 y cierre propuesto hasta M-010)
    • DOC-300 — Arquitectura General del Sistema (y continuación de componentes y seguridad)
    • DOC-301 — Arquitectura Backend en FastAPI (v2.0) y Esquema General de Base de Datos (sección 13.1)
    • DOC-400 — Modelo de Datos y Diseño de Base de Datos (DDL inicial y cierre completo para PostgreSQL)
El objetivo es que los responsables cuenten con una visión clara, unificada y accionable de lo que ya está definido, qué decisiones sostienen el alcance, dónde existen vacíos o matices por resolver y qué mejoras técnicas y funcionales conviene incorporar antes de avanzar a implementación plena.

2. Resumen Ejecutivo del Proyecto y Reglas de Gobierno
2.1 Problema que resuelve y visión del producto
El proyecto busca eliminar la dispersión de información clínica que hoy ocurre mediante anotaciones en papel, envíos informales por mensajería (como WhatsApp) y archivos PDF individuales por paciente. La solución centraliza las lecturas de presión arterial en una base de datos en línea, permitiendo que los pacientes registren manualmente sus mediciones con cualquier tensiómetro y que los médicos supervisen a múltiples pacientes desde un navegador web sin gestionar archivos sueltos.

2.2 Gobernanza y regla de trazabilidad (MEMORIA_PROYECTO.md)
    • Se establece MEMORIA_PROYECTO.md como fuente de verdad histórica.
    • Cada decisión relevante debe registrarse como una nueva entrada numerada (Decisión XXX) sin alterar entradas previas, explicitando qué se decidió, por qué se decidió, cuándo se decidió y qué impacto tiene.
    • Toda nueva propuesta debe evaluarse frente a cinco criterios obligatorios:
        1. Simplicidad para el paciente.
        2. Valor para el médico.
        3. Compatibilidad con el MVP.
        4. Coste de implementación.
        5. Impacto sobre el alcance del proyecto.
2.3 Alcance del MVP y exclusiones explícitas
El MVP (versión 1.0) está acotado para salir rápido, mantenerse con facilidad por un desarrollador independiente y entregar valor real:

Incluido en el MVP	Excluido del MVP
Inicio de sesión y autenticación por rol (PACIENTE, MEDICO, ADMIN),Excluido del MVP	Inteligencia Artificial (IA)
Registro manual de lecturas (Fecha, Hora, Sistólica, Diastólica, Pulso), Excluido del MVP	Integración Bluetooth o con dispositivos médicos específicos
Historial de mediciones y visualización de gráficas de evolución, Excluido del MVP	Chat médico-paciente o mensajería interna
Dashboard médico multipaciente y gestión de pacientes/asignaciones, Excluido del MVP	Videollamadas
Alertas visuales mediante semáforo de estados (Verde, Amarillo, Rojo) y configuración de umbrales, Excluido del MVP	Generación automática o flujo principal basado en PDFs
Persistencia centralizada en PostgreSQL y acceso 24/7 vía HTTPS, Excluido del MVP	Notificaciones Push avanzadas e integración hospitalaria / EHR
3. Análisis por Documento y Componente del Sistema
3.1 Requisitos, Historias de Usuario y Casos de Uso (DOC-001, DOC-100, DOC-101, DOC-102)
    • Actores definidos:
        ◦ Paciente: Inicia sesión (CU-001), registra lecturas manuales (CU-002, HU-001), consulta su historial (CU-003, HU-002) y revisa gráficas por período (CU-004, HU-003).
        ◦ Médico: Inicia sesión (CU-101), consulta su listado de pacientes asignados (CU-102, HU-101), revisa el detalle clínico (CU-103), explora el historial completo (CU-104, HU-102), revisa alertas por semáforo (CU-105, HU-103) y configura umbrales (CU-106, HU-104).
        ◦ Administrador: Crea cuentas de médicos (CU-201, HU-201), crea cuentas de pacientes (CU-202, HU-202) y asigna pacientes a médicos (CU-203, HU-203).
        ◦ Sistema (procesos automáticos): Registra fecha y hora (CU-301), calcula el estado clínico frente a umbrales (CU-302) y resalta alertas visuales (CU-303).
    • Coherencia alcanzada: Existe correspondencia directa entre las 10 historias de usuario (HU), los casos de uso (CU) y el alcance del MVP.
3.2 Experiencia del Paciente (DOC-202)
    • Principio rector: Registrar una lectura en menos de 15 segundos, con un diseño de simplicidad extrema orientado a adultos mayores o usuarios con poca experiencia digital: tamaño mínimo de fuente de 18 px, botones principales de al menos 56 px de alto, alto contraste, pantallas limpias y pocas acciones por vista.
    • Flujo y pantallas (P-001 a P-008):
        ◦ P-001 Login (correo y contraseña).
        ◦ P-002 Pantalla Principal / Registro de Lectura: captura directa de Sistólica (80 - 300), Diastólica (40 - 200) y Pulso (30 - 250) y botón GUARDAR LECTURA.
        ◦ P-003 Confirmación: feedback inmediato con última lectura (Sistólica / Diastólica y Pulso) y accesos a NUEVA LECTURA o VER HISTORIAL.
        ◦ P-004 Historial con filtros (Últimos 7 días, Últimos 30 días, Últimos 90 días, Todo).
        ◦ P-005 Detalle de Lectura (Fecha, Hora, Sistólica, Diastólica, Pulso, Estado: VERDE/AMARILLO/ROJO).
        ◦ P-006 Gráficas de sistólica, diastólica y pulso por períodos (7 días, 30 días, 90 días, Histórico).
        ◦ P-007 Mi Cuenta y P-008 Cambio de Contraseña (mínimo 8 caracteres y confirmación).
3.3 Experiencia del Médico (DOC-203)
    • Principio rector: Identificar en menos de 60 segundos qué pacientes requieren atención prioritaria desde PC, laptop o tablet vía navegador web.
    • Flujo y pantallas: El documento original presenta el flujo general, menú principal (Dashboard, Pacientes, Alertas, Configuración, Mi Perfil, Cerrar Sesión) y las pantallas M-001 (Login), M-002 (Dashboard con totales y conteos Verde, Amarillo, Rojo más pacientes con alertas), M-003 (Listado con búsqueda, filtros Todos, Verdes, Amarillos, Rojos, Sin Lecturas Recientes), M-004 (Detalle de Paciente) y el inicio de M-005 (Historial de Lecturas).
    • Cierre realizado: Se completó M-005 y se redactaron las pantallas faltantes (M-006 Gráficas del Paciente, M-007 Centro de Alertas, M-008 Configuración de Umbrales, M-009 Mi Perfil y M-010 Cambio de Contraseña) manteniendo el mismo lenguaje y alcance del MVP.
3.4 Arquitectura General y Backend (DOC-300 y DOC-301)
    • Enfoque arquitectónico (DA-006 a DA-009):
        ◦ Un solo backend en Python + FastAPI bajo el patrón de Monolito Modular, descartando microservicios por su sobrecosto operativo y complejidad innecesaria para el objetivo de escalar de decenas a cientos/miles de pacientes y médicos con un solo desarrollador.
        ◦ Separación estricta en capas: Endpoint (api/) → Schema (schemas/) → Service (services/) → Repository (repositories/) → PostgreSQL. Toda la lógica de negocio y validación clínica vive en services/, nunca en los routers de api/, y todo acceso a datos pasa por repositories/.
        ◦ Seguridad y operación: Autenticación mediante JWT, contraseñas con bcrypt, control de roles (PACIENTE, MEDICO, ADMIN), SQLAlchemy como ORM, Alembic para migraciones, middleware global de excepciones, logging (INFO, WARNING, ERROR), meta de latencia inferior a 300 ms en el 95% de consultas y cobertura de pruebas mínima del 70% en el MVP.
    • Corrección arquitectónica clave: En la versión inicial de DOC-300, el diagrama mostraba al portal médico apuntando directo a la base de datos; se corrigió para que tanto la PWA del paciente como el portal web del médico consuman la API REST de FastAPI sobre HTTPS.
3.5 Modelo de Datos y Base de Datos (DOC-301 sección 13.1 y DOC-400)
    • Entidades nucleares:
        ◦ usuarios: identidad, email único, password_hash, rol (PACIENTE, MEDICO, ADMIN), activo y fecha_creacion.
        ◦ pacientes (1:1 con usuarios): usuario_id único, fecha_nacimiento, sexo, telefono, observaciones, fecha_registro.
        ◦ medicos (1:1 con usuarios): usuario_id único, especialidad, cedula_profesional, telefono, fecha_registro.
        ◦ asignaciones (N:M entre medicos y pacientes con unicidad (medico_id, paciente_id) y bandera activa): permite que un médico lleve múltiples pacientes y que un paciente pueda tener más de un médico asignado.
        ◦ lecturas (1:N con pacientes): paciente_id, fecha_hora, sistolica, diastolica, pulso, comentarios, origen (PWA_MANUAL), creado_en, con restricciones CHECK de rango y coherencia (sistolica > diastolica).
        ◦ configuracion_alertas (1:1 con medicos en el ERD inicial): umbrales para estados amarillo y rojo en sistólica, diastólica y pulso.
    • Cierre realizado: Se completó el DDL en PostgreSQL para medicos, asignaciones, lecturas, configuracion_alertas y audit_log, junto con índices clave.
4. Inconsistencias y Vacíos Detectados Durante la Revisión
A lo largo de los documentos se identificaron puntos que conviene aclarar o unificar para evitar ambigüedades al programar:

    1. Fragmentos incompletos en los textos originales: DOC-203 se cortaba en M-005 sin detallar M-006 a M-010; DOC-300 se cortaba al iniciar Componentes del Sistema; y DOC-400 se detenía al abrir CREATE TABLE medicos.
    2. Fecha y hora de la lectura (CU-002 vs. CU-301 vs. DOC-400): CU-301 indica que el sistema registra fecha y hora del servidor al recibir la lectura, mientras que DOC-001 y DOC-400 consideran fecha y hora de la medición y creado_en de auditoría. Si un paciente anota en la app una lectura tomada minutos antes o con retraso de conexión, distinguir entre fecha_hora (momento de la medición, por defecto ahora) y creado_en (marca temporal de recepción en servidor, preferiblemente en TIMESTAMPTZ) evita perder precisión clínica.
    3. Alcance de la configuración de umbrales (DOC-203 vs. DOC-301 / DOC-400): En M-008 se menciona tanto configuración general como personalizada por paciente, mientras que en el modelo configuracion_alertas aparece 1:1 con medicos. Debe definirse explícitamente si en el MVP el umbral es único por médico (o global con valores por defecto) para no complicar el esquema ni la lógica de cálculo de estados.
    4. Criterio de Sin Lecturas Recientes (M-003): El filtro aparece en el listado médico, pero no especifica el umbral temporal (por ejemplo, más de 24 h, 48 h o 72 h sin nuevas lecturas).
    5. Pequeñas diferencias de nomenclatura y datos de ejemplo: En DOC-202 el cuarto filtro se llama Todo en historial (P-004) y Histórico en gráficas (P-006); en DOC-203 el ejemplo de María López aparece en Rojo (190 / 120) en M-002 y en Amarillo (150/95) en M-003; y en DOC-001 / DOC-202 / DOC-203 convendrá alinear las decisiones y numeraciones de documentos (DOC-300, DOC-301, DOC-302, DOC-400, DOC-500) en MEMORIA_PROYECTO.md.
5. Observaciones y Propuestas de Mejora
A continuación se consolidan todas las mejoras propuestas para fortalecer la calidad, seguridad, mantenibilidad y usabilidad del sistema sin romper el alcance del MVP:
5.1 Mejoras de Arquitectura y Backend
    1. Conservar el Patrón Repository y la Capa de Servicios (DA-007 y DA-008): Aunque muchos ejemplos rápidos de FastAPI mezclan consultas y reglas en los endpoints, mantener Repository y concentrar toda la lógica clínica y validaciones en services/ aísla el acceso a PostgreSQL, facilita pruebas unitarias y permite añadir caché o modificar consultas sin reescribir rutas.
    2. Mantener un único backend con control por roles: Evitar dividir el sistema en múltiples APIs separadas (api-paciente, api-medico). Un monolito modular único con JWT y validación de rol/propiedad/asignación reduce costos de despliegue y evita duplicar reglas de negocio.
    3. Incorporar la tabla audit_log desde el MVP: Registrar id, usuario_id, accion, tabla, registro_id, fecha_hora e ip (permitiendo usuario_id nulo para eventos previos a autenticación o fallos de login) ofrece trazabilidad ante cambios, altas, asignaciones o revisiones clínicas con un esfuerzo mínimo.
    4. Definir reglas claras de ciclo de vida y borrado lógico: Evitar el borrado físico de datos clínicos o de usuarios; usar estados como activo o activa (BOOLEAN) para conservar la integridad histórica de lecturas y asignaciones.
5.2 Mejoras de Base de Datos y Reglas Clínicas
    5. Estandarizar marcas de tiempo (TIMESTAMPTZ) y validar coherencia de presión: Usar TIMESTAMPTZ en columnas temporales y aplicar validaciones tanto en Pydantic/Service como en restricciones CHECK de PostgreSQL, incluyendo sistolica > diastolica además de los rangos base (80-300, 40-200, 30-250).
    6. Añadir índices compuestos orientados a las consultas reales: Complementar los índices individuales con un índice compuesto en lecturas (paciente_id, fecha_hora DESC) para acelerar la obtención de la última lectura, el historial paginado y las series temporales de gráficas.
    7. Aclarar la lógica del semáforo (Verde, Amarillo, Rojo) y su carácter orientativo: Documentar explícitamente cómo se evalúan sistólica, diastólica y pulso frente a los umbrales (por ejemplo, si el peor indicador determina el color del estado o de la lectura, y qué ocurre si no hay umbrales personalizados) y aclarar que los colores son una ayuda visual de seguimiento/triaje y no sustituyen el juicio clínico médico.
5.3 Mejoras de Experiencia de Usuario (Paciente y Médico) y Gobierno
    8. Ajustar la PWA a adultos mayores en la práctica: Además de fuentes desde 18 px, botones de al menos 56 px y alto contraste, usar inputmode="numeric" en los campos numéricos, mantener sesión persistente segura para evitar re-ingresos tediosos en cada toma, autocompletar fecha/hora con opción discreta de ajuste si la toma fue anterior y mostrar mensajes de error breves y sin tecnicismos.
    9. Definir parámetros operativos del portal médico: Especificar el criterio exacto de Sin Lecturas Recientes (por ejemplo, > 48 horas o > 72 horas sin lectura), unificar nombres de filtros (Todo vs. Histórico) y asegurar que el dashboard, el listado de pacientes y el centro de alertas consulten siempre el mismo cálculo vigente de estado.
    10. Actualizar y consolidar la documentación pendiente antes de codificar en grande: Cerrar formalmente DOC-302 (Arquitectura Frontend), DOC-500 (Diseño de API REST) y las entradas correspondientes en MEMORIA_PROYECTO.md siguiendo la regla Decisión XXX para mantener la trazabilidad completa del proyecto.
6. Próximos Pasos Sugeridos para el Equipo Responsable
    1. Validar este concentrado y las aclaraciones de negocio (fecha/hora de lectura vs. servidor, alcance de umbrales por médico vs. por paciente y criterio de Sin Lecturas Recientes).
    2. Registrar las nuevas decisiones en MEMORIA_PROYECTO.md (Decisión XXX) antes de iniciar la construcción de cada módulo.
    3. Completar DOC-302 (Arquitectura Frontend) y DOC-500 (Diseño de API REST) como puente directo hacia el código en FastAPI, SQLAlchemy/Alembic, la PWA del paciente y el portal médico.

Por lo que describes, parece que ya has creado el proyecto. Mi recomendación es que empieces llenando el Backlog con todo lo que ya está definido en tu DOC-001 y luego vayas moviendo elementos a Pendiente según el orden de construcción.

¿Qué va en Backlog?

Todo lo que sabes que habrá que hacer, pero que no vas a empezar inmediatamente.

Épica: Infraestructura
Crear repositorio principal
Configurar FastAPI
Configurar PostgreSQL
Configurar entorno de desarrollo
Configurar despliegue inicial
Épica: Autenticación
Modelo de usuarios
Registro de médico
Registro de paciente
Inicio de sesión
Sistema de roles
Épica: Paciente
Pantalla principal
Formulario de captura de presión arterial
Validación de datos
Historial de lecturas
Edición de lectura
Eliminación de lectura
Épica: Médico
Lista de pacientes
Búsqueda de pacientes
Vista individual de paciente
Historial completo
Dashboard médico
Épica: Visualización
Gráfica de sistólica
Gráfica de diastólica
Gráfica de pulso
Filtros por fechas
Épica: Alertas
Clasificación Verde
Clasificación Amarillo
Clasificación Rojo
Indicadores visuales
¿Qué movería hoy a Pendiente?

Solo las tareas necesarias para construir los cimientos.

Sprint 1 - Base del sistema
Diseñar base de datos
Crear proyecto FastAPI
Configurar PostgreSQL
Crear tabla usuarios
Crear tabla pacientes
Crear tabla lecturas
Implementar login
Crear API para registrar lecturas
Orden recomendado de desarrollo

No empieces por las gráficas.

Hazlo así:

1. Base de datos
     ↓
2. API FastAPI
     ↓
3. Login
     ↓
4. Registro de lecturas
     ↓
5. Historial
     ↓
6. Dashboard médico
     ↓
7. Gráficas
     ↓
8. Alertas

Primera tarea que debería entrar en "En desarrollo"

Diseñar la base de datos.

Porque todo depende de ella:

Usuario
├── Médico
└── Paciente

Paciente
└── LecturasPresion


Tablas iniciales:

usuarios
---------
id
nombre
email
password_hash
rol

pacientes
----------
id
usuario_id
fecha_nacimiento
sexo

lecturas
---------
id
paciente_id
fecha_hora
sistolica
diastolica
pulso
estado


Si sigues esa secuencia, evitarás rehacer trabajo más adelante y tendrás un MVP funcional mucho antes.
