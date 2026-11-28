MEMORÁNDUM TÉCNICO Y DE ALCANCE DE PROYECTO
Para: Grupo de Responsables del Proyecto

De: Análisis Técnico y Funcional del Proyecto

Fecha original: 25 de noviembre de 2026
Actualización documental: 28 de noviembre de 2026

Asunto: Concentrado integral de análisis documental, arquitectura, modelo de datos y propuestas de mejora — Monitor de Presión Arterial para Seguimiento Médico

1. Propósito del Memorándum
Este documento reúne de forma estructurada y completa el análisis realizado sobre la documentación revisada hasta el momento para el Monitor de Presión Arterial para Seguimiento Médico:

    • MEMORIA-PROYECTO.md (Sesión 001 — 2026-11-25)
    • DOC-001 — Chuleta Maestra
    • DOC-100 — Product Requirements Document (PRD)
    • DOC-101 — Historias de Usuario (HU-001 a HU-004, HU-101 a HU-104, HU-201 a HU-202)
    • DOC-102 — Casos de Uso (CU-001 a CU-005, CU-101 a CU-106, CU-201 a CU-202, CU-301 a CU-303)
    • DOC-202 — Wireframes Funcionales: Aplicación Paciente (P-001 a P-008)
    • DOC-203 — Wireframes Funcionales: Portal Médico (M-001 a M-010)
    • DOC-300 — Arquitectura General del Sistema (y continuación de componentes y seguridad)
    • DOC-301 — Arquitectura Backend en FastAPI (v2.0) y Esquema General de Base de Datos (sección 13.1)
    • DOC-400 — Modelo de Datos y Diseño de Base de Datos (DDL inicial y cierre completo para PostgreSQL)
    • DOC-500 — Diseño de API REST (FastAPI), rutas, permisos y auditoría
El objetivo es que los responsables cuenten con una visión clara, unificada y accionable de lo que ya está definido, qué decisiones sostienen el alcance, dónde existen vacíos o matices por resolver y qué mejoras técnicas y funcionales conviene incorporar antes de avanzar a implementación plena.

2. Resumen Ejecutivo del Proyecto y Reglas de Gobierno
2.1 Problema que resuelve y visión del producto
PresionWeb es una herramienta externa de consulta y extensión del equipo físico de medición de presión arterial. Permite registrar manualmente mediciones y consultarlas en la PWA y el portal médico; no es ni sustituye el expediente clínico del médico, que permanece en su propio sistema.

2.2 Gobernanza y regla de trazabilidad (MEMORIA-PROYECTO.md)
    • Se establece MEMORIA-PROYECTO.md como fuente de verdad histórica.
    • Cada decisión relevante debe registrarse como una nueva entrada numerada (Decisión XXX) sin alterar entradas previas, explicitando qué se decidió, por qué se decidió, cuándo se decidió y qué impacto tiene.
    • Toda nueva propuesta debe evaluarse frente a cinco criterios obligatorios:
        1. Simplicidad para el paciente.
        2. Valor para el médico.
        3. Compatibilidad con el MVP.
        4. Coste de implementación.
        5. Impacto sobre el alcance del proyecto.
2.3 Alcance del MVP y exclusiones explícitas
El MVP (versión 1.0) está acotado para salir rápido, mantenerse con facilidad por un desarrollador independiente y entregar valor real. El paciente accede sin contraseña mediante passkey WebAuthn; el token reutilizable de selección del médico principal es independiente y no autentica la PWA.

Incluido en el MVP	Excluido del MVP
Inicio de sesión y autenticación por rol (PACIENTE, MEDICO, ADMIN)	Inteligencia Artificial (IA)
Registro manual de lecturas (Fecha, Hora, Sistólica, Diastólica, Pulso)	Integración Bluetooth o con dispositivos médicos específicos
Historial de mediciones y visualización de gráficas de evolución	Chat médico-paciente o mensajería interna
Dashboard médico multipaciente y gestión de pacientes/asignaciones	Videollamadas
Alertas visuales mediante semáforo de estados (Verde, Amarillo, Rojo) y configuración de umbrales	Generación automática o flujo principal basado en PDFs
Persistencia centralizada en PostgreSQL y acceso 24/7 vía HTTPS	Notificaciones Push avanzadas e integración hospitalaria / EHR
3. Análisis por Documento y Componente del Sistema
3.1 Requisitos, Historias de Usuario y Casos de Uso (DOC-001, DOC-100, DOC-101, DOC-102)
    • Actores definidos:
        ◦ Paciente: Inicia sesión (CU-001), registra lecturas manuales (CU-002, HU-001), consulta su historial (CU-003, HU-002) y revisa gráficas por período (CU-004, HU-003).
        ◦ Médico: Inicia sesión (CU-101), consulta cifras de todos los pacientes dados de alta (CU-102, HU-101), revisa detalle e historial (CU-103/104, HU-102), revisa alertas (CU-105, HU-103) y configura umbrales solo si es el principal elegido por el paciente (CU-106, HU-104).
        ◦ Administrador: Crea cuentas de médicos (CU-201, HU-201) y pacientes (CU-202, HU-202); no elige al médico principal.
        ◦ Sistema (procesos automáticos): Registra fecha y hora (CU-301), calcula el estado clínico frente a umbrales (CU-302) y resalta alertas visuales (CU-303).
    • Coherencia alcanzada: Existe correspondencia directa entre las 10 historias de usuario (HU), los casos de uso (CU) y el alcance del MVP.
3.2 Experiencia del Paciente (DOC-202)
    • Principio rector: Registrar una lectura en menos de 15 segundos, con un diseño de simplicidad extrema orientado a adultos mayores o usuarios con poca experiencia digital: tamaño mínimo de fuente de 18 px, botones principales de al menos 56 px de alto, alto contraste, pantallas limpias y pocas acciones por vista.
    • Flujo y pantallas (P-001 a P-008):
        ◦ P-001 Acceso sin contraseña con passkey WebAuthn; activación asistida en consulta.
        ◦ P-002 Pantalla Principal / Registro de Lectura: captura directa de Sistólica (80 - 300), Diastólica (40 - 200) y Pulso (30 - 250) y botón GUARDAR LECTURA.
        ◦ P-003 Confirmación: feedback inmediato con última lectura (Sistólica / Diastólica y Pulso) y accesos a NUEVA LECTURA o VER HISTORIAL.
        ◦ P-004 Historial con filtros (Últimos 7 días, Últimos 30 días, Últimos 90 días, Todo).
        ◦ P-005 Detalle de Lectura (Fecha de registro, Hora de registro, Sistólica, Diastólica, Pulso y Estado devuelto por el backend; SIN CLASIFICAR si no hay umbrales). La visibilidad del estado de color depende de umbrales validados.
        ◦ P-006 Gráficas de sistólica, diastólica y pulso por períodos (7 días, 30 días, 90 días, Histórico).
        ◦ P-007 Mi Cuenta; P-008 Recuperación asistida y auditada de passkey, sin contraseña para paciente.
3.3 Experiencia del Médico (DOC-203)
    • Principio rector: Identificar en menos de 60 segundos qué pacientes requieren atención prioritaria desde PC, laptop o tablet vía navegador web.
    • Flujo y pantallas: DOC-203 contiene M-001 a M-010, el filtro “Sin Lecturas Recientes en las últimas 72 horas” y configuración compartida de umbrales por paciente. Se añadió el encabezado que faltaba a M-005; la pantalla y sus datos ya estaban en el archivo.
    • El portal presenta alertas prioritarias solo a los médicos; el paciente no recibe mensajes ni notificaciones, aunque puede consultar el estado de cada lectura cuando los umbrales estén configurados y validados.
3.4 Arquitectura General y Backend (DOC-300 y DOC-301)
    • Enfoque arquitectónico (DA-006 a DA-009):
        ◦ Un solo backend en Python + FastAPI bajo el patrón de Monolito Modular, descartando microservicios por su sobrecosto operativo y complejidad innecesaria para el objetivo de escalar de decenas a cientos/miles de pacientes y médicos con un solo desarrollador.
        ◦ Separación estricta en capas: Endpoint (api/) → Schema (schemas/) → Service (services/) → Repository (repositories/) → PostgreSQL. Toda la lógica de negocio y validación clínica vive en services/, nunca en los routers de api/, y todo acceso a datos pasa por repositories/.
        ◦ Seguridad y operación: JWT y control de roles (PACIENTE, MEDICO, ADMIN); contraseñas con bcrypt para MEDICO y ADMIN. El paciente inicia sesión con passkey WebAuthn, diferente del token reusable para designar médico principal. SQLAlchemy como ORM, Alembic para migraciones, middleware global de excepciones, logging (INFO, WARNING, ERROR), meta de latencia inferior a 300 ms en el 95% de consultas y cobertura de pruebas mínima del 70% en el MVP.
        ◦ Frontend aprobado en la Decisión 031: React + TypeScript para PWA y portal; React Router v7 Framework Mode en SPA con Vite; npm workspaces y cliente API compartido; `vite-plugin-pwa` solo en la PWA; CSS Modules sin gestor global de estado al inicio. El service worker almacena recursos estáticos, nunca datos del paciente, y no se contempla captura offline.
    • Corrección arquitectónica clave: En la versión inicial de DOC-300, el diagrama mostraba al portal médico apuntando directo a la base de datos; se corrigió para que tanto la PWA del paciente como el portal web del médico consuman la API REST de FastAPI sobre HTTPS.
3.5 Modelo de Datos y Base de Datos (DOC-301 sección 13.1 y DOC-400)
    • Entidades nucleares:
        ◦ usuarios: identidad, email único, password_hash nullable (NULL para PACIENTE; requerido para MEDICO y ADMIN), rol, activo y fecha_creacion. El acceso del paciente se apoya en credenciales públicas passkey WebAuthn; no se almacena contraseña, biometría ni clave privada.
        ◦ credenciales_passkey y activaciones_passkey: clave pública por dispositivo y activaciones de un solo uso por 10 minutos para alta/recuperación; el código se almacena como hash y los desafíos temporales no se registran en audit_log.
        ◦ pacientes (1:1 con usuarios): usuario_id único, fecha_nacimiento, sexo, telefono, observaciones, fecha_registro.
        ◦ medicos (1:1 con usuarios): usuario_id único, especialidad, cedula_profesional, telefono, fecha_registro.
        ◦ relación de médico principal y acceso: en consulta MEDICO o ADMIN verifica la identidad e inicia una activación passkey de un solo uso (10 minutos); el paciente crea su passkey, captura datos generales y registra la primera lectura. Después ADMIN genera el token reutilizable de selección, con vigencia de 12 meses desde su emisión. MEDICO autenticado registra el token presentado por el paciente en POST /api/v1/medico/me/selecciones-medico-principal; ADMIN no designa al principal. La passkey no es el token. Si el token se revoca, el paciente autenticado solicita reactivación y ADMIN activa el mismo token por otros 12 meses. Todos los médicos activos pueden consultar cifras de cualquier paciente dado de alta.
        ◦ lecturas (1:N con pacientes): sistólica, diastólica, pulso y hora de registro asignada por el servidor; no se permite fecha retroactiva.
        ◦ configuracion_alertas (0..1 por paciente): propuesta de iniciar con el protocolo de presión elegido por el responsable y pulso <50 = rojo; el médico principal elegido por el paciente puede modificar ambos. Todos los médicos pueden consultar la configuración. Si presión o pulso es rojo, el estado general es rojo; un pulso ≥50 no cambia por sí solo el color de presión. Validado por el responsable médico del proyecto (Decisión 032); revisión posterior con colegas prevista.
    • DOC-400 incorpora la relación principal y credenciales passkey; el responsable médico del proyecto validó clínicamente el protocolo inicial (Decisión 032). Se prevé una revisión posterior con colegas y se evaluarán sus observaciones cuando se reciban.
4. Inconsistencias y Vacíos Detectados Durante la Revisión
A lo largo de los documentos se identificaron puntos que conviene aclarar o unificar para evitar ambigüedades al programar:

    1. Estado documental a verificar contra los archivos actuales: DOC-203 incluye M-001 a M-010, aunque el encabezado M-005 faltaba antes de esta revisión; DOC-300 contiene los componentes, pero sus diagramas de comunicación no mostraban claramente las dos interfaces conectadas a FastAPI; DOC-400 contiene DDL para las entidades principales y audit_log. Estas observaciones sustituyen el diagnóstico de fragmentos truncados y deben revisarse si cambian los documentos fuente.
    2. Fecha y hora de la lectura (CU-002, CU-301 y DOC-400): Resuelto en la Decisión 025. El servidor asigna fecha_hora; se conserva en UTC junto con creado_en y zona_horaria_registro para mostrar la hora local de captura. El paciente no introduce una hora retroactiva.
    3. Acceso, token y médico principal: La passkey WebAuthn autentica al paciente y el token reutilizable (12 meses) solo designa/cambia al médico principal; son independientes. La activación y recuperación asistidas requieren verificación presencial y un código de un uso válido 10 minutos. El médico autenticado registra la selección mediante POST /api/v1/medico/me/selecciones-medico-principal. ADMIN genera/reactiva el token, pero no designa al principal. Detalle en DOC-500 y Decisión 030.
    4. Retención y separación del expediente: token, cinco años; seguridad general, doce meses. Los plazos de auditoría asociados a datos de salud siguen sujetos a revisión legal/privacidad. PresionWeb es externa al expediente clínico, que el médico conserva en su propio sistema.
    5. Reglas clínicas: el producto conserva el protocolo inicial elegido, la regla de sistólica aislada y pulso <50 rojo; si presión o pulso es rojo, el estado general es rojo. El responsable médico del proyecto confirmó su validación clínica (Decisión 032); la revisión con colegas será posterior.
    6. Alta activa: la primera lectura se registra en consulta y completa el alta activa. El flujo inicia con activación passkey y captura de datos; si no se registra la primera lectura, el alta queda incompleta.
5. Observaciones y Propuestas de Mejora
A continuación se consolidan todas las mejoras propuestas para fortalecer la calidad, seguridad, mantenibilidad y usabilidad del sistema sin romper el alcance del MVP:
5.1 Mejoras de Arquitectura y Backend
    1. Conservar el Patrón Repository y la Capa de Servicios (DA-007 y DA-008): Aunque muchos ejemplos rápidos de FastAPI mezclan consultas y reglas en los endpoints, mantener Repository y concentrar toda la lógica clínica y validaciones en services/ aísla el acceso a PostgreSQL, facilita pruebas unitarias y permite añadir caché o modificar consultas sin reescribir rutas.
    2. Mantener un único backend con control por roles: Evitar dividir el sistema en múltiples APIs separadas (api-paciente, api-medico). Un monolito modular único con JWT y permisos diferenciados para lectura de cifras y edición del médico principal reduce costos de despliegue y evita duplicar reglas de negocio.
    3. Incorporar la tabla audit_log desde el MVP: Registrar id, usuario_id, accion, tabla, registro_id, fecha_hora e ip (permitiendo usuario_id nulo para eventos previos a autenticación o fallos de login) ofrece trazabilidad ante cambios, altas, asignaciones o revisiones clínicas con un esfuerzo mínimo.
    4. Definir reglas claras de ciclo de vida y borrado lógico: Evitar el borrado físico de datos clínicos o de usuarios; usar estados como activo o activa (BOOLEAN) para conservar la integridad histórica de lecturas y asignaciones.
5.2 Mejoras de Base de Datos y Reglas Clínicas
    5. Estandarizar marcas de tiempo (TIMESTAMPTZ) y validar coherencia de presión: Usar TIMESTAMPTZ en columnas temporales y aplicar validaciones tanto en Pydantic/Service como en restricciones CHECK de PostgreSQL, incluyendo sistolica > diastolica además de los rangos base (80-300, 40-200, 30-250).
    6. Añadir índices compuestos orientados a las consultas reales: Complementar los índices individuales con un índice compuesto en lecturas (paciente_id, fecha_hora DESC) para acelerar la obtención de la última lectura, el historial paginado y las series temporales de gráficas.
    7. Implementar umbrales y semáforo conforme al protocolo validado por el responsable médico del proyecto (Decisión 032): ROJO si presión o pulso resulta rojo; pulso ≥50 no cambia por sí solo el color de presión. Sin configuración, la lectura queda SIN CLASIFICAR, sin semáforo ni alerta. Registrar y evaluar las observaciones de colegas cuando se reciban.
5.3 Mejoras de Experiencia de Usuario (Paciente y Médico) y Gobierno
    8. Ajustar la PWA a adultos mayores en la práctica: Además de fuentes desde 18 px, botones de al menos 56 px y alto contraste, usar inputmode="numeric", mantener sesión persistente segura y mostrar mensajes breves. La hora de registro la asigna el servidor; el paciente no introduce una hora anterior.
    9. Revisar parámetros operativos del portal médico: DOC-203 y DOC-500 usan 72 horas para “Sin Lecturas Recientes”. Sigue pendiente uniformar “Todo” vs. “Histórico” y validar que dashboard, listado y alertas representen los estados, incluido SIN CLASIFICAR.
    10. Revisar y aprobar el alcance de DOC-302, DOC-400 y DOC-500. El responsable aprobó los tres documentos el 2026-11-28; el alcance de nombre y cifras quedó definido en la Decisión 034 y la línea 10 de `agente/PENDIENTES.md` está cerrada.
6. Próximos Pasos Sugeridos para el Equipo Responsable
    1. Aprobación de DOC-302, DOC-400 y DOC-500 completada; incorporar en futuros cambios las decisiones posteriores que modifiquen el diseño.
    2. Incorporar las observaciones de colegas sobre umbrales/estados cuando se reciban; obtener revisión legal/privacidad de conservación antes de producción.
    3. Definir el alcance operativo de disponibilidad 24/7 y los asuntos de producto aún pendientes en `agente/PENDIENTES.md`.

7. Estado actual y límites de avance

    • El proyecto permanece en análisis y diseño; no hay implementación funcional de la PWA, el portal médico ni el portal ADMIN.
    • DOC-302, DOC-400 y DOC-500 están aprobados por el responsable del proyecto; la línea 10 de `agente/PENDIENTES.md` está cerrada.
    • Las lecturas son inmutables: no se editan ni se borran. Un error se corrige mediante una nueva lectura.
    • El protocolo inicial cuenta con validación del responsable médico del proyecto; se esperan observaciones posteriores de colegas (Decisión 032).
    • La revisión legal/privacidad de conservación de datos de salud y auditoría, y la definición operativa de disponibilidad 24/7, continúan pendientes.
