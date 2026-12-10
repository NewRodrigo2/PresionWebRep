# Pendientes del proyecto

Las prioridades son sugeridas para ordenar la revisión. Una propuesta no equivale a una decisión aprobada.

## Alineación de implementación con requisitos aprobados

- [x] Alinear la base del backend con DOC-400 y DOC-500: autenticación/roles, lecturas autenticadas e inmutables, hora asignada por servidor, auditoría, passkeys, tokens, umbrales aprobados y rutas de consulta. Evidencia: modelos, esquemas, servicios y endpoints bajo `backend/app/`; revisión estática de sintaxis completada el 2026-12-03. No se ejecutaron pruebas ni migraciones por instrucción del responsable.
- [x] Revisar y conciliar la base de datos existente antes de aplicar Alembic. Evidencia (2026-12-05): `presionweb` estaba vacía y sin historial Alembic; se aplicó `0001_esquema_inicial`, se corrigió el nombre `vence_en` de activaciones de passkey para satisfacer su constraint y se verificó `alembic check` sin diferencias. Las 13 tablas quedaron vacías. `pytest` no encontró pruebas automatizadas.
- [x] Resolver la discrepancia DOC-400/API/modelo sobre email de pacientes. Decisión 039 (2026-12-06): opcional para PACIENTE; obligatorio para MEDICO/ADMIN. DOC-400 y DOC-500 alineados; modelo y esquema backend ya aceptaban NULL.
- [x] Instalar y fijar las dependencias declaradas (`email-validator==2.4.0`, `tzdata==2026.6`) en desarrollo. Evidencia (2026-12-06): instaladas en `backend/.venv` y fijadas en `backend/requirements.txt`; instalar también al preparar el entorno de despliegue.
- [x] Migrar la PWA existente de HTML/JavaScript al stack aprobado React + TypeScript, React Router v7 Framework Mode SPA, Vite, npm workspaces y cliente API compartido. Evidencia (2026-12-05): workspace `frontend/` con PWA y shell portal; flujos actuales migrados; typecheck y builds de ambas apps correctos. PWA usa `vite-plugin-pwa` solo para recursos estáticos.
- [x] Implementar en la PWA las pantallas aprobadas de historial, gráficas y cuenta. Evidencia (2026-12-05): navegación autenticada; historial con ventanas 7/30/90 días y todo, estado del backend y comentarios; gráficas cronológicas de sistólica, diastólica y pulso con períodos aprobados; cuenta con datos de `/auth/me`, estado/vigencia del token, solicitud de reactivación y cierre de sesión. No se añadieron edición/borrado ni reglas clínicas en frontend.
- [x] Crear los portales visuales médico y administrativo conforme a DOC-203/DOC-302. Evidencia (2026-12-05): el portal médico implementa acceso MEDICO, dashboard, lista/búsqueda/filtros, detalle, historial, gráficas con referencias de umbral, alertas, consulta/edición protegida de umbrales, perfil y cambio de contraseña. El portal administrativo implementa A-001 para listar solicitudes y reactivar el mismo token tras reautenticación reforzada. Ambos usan cliente API compartido; no se presentan campos de ficha fuera del acceso aprobado. Sin verificación automatizada en esta tarea.
- [x] Confirmar que reingresar contraseña ADMIN y emitir un JWT de cinco minutos satisface el requisito aprobado de autenticación reforzada para reactivar tokens. Evidencia (2026-12-05): confirmación explícita del responsable registrada en la Decisión 036 de `docs/MEMORIA-PROYECTO.md`.
- [x] Implementar límites de frecuencia para autenticación y activación/recuperación passkey, incluyendo respuestas 429. Evidencia (2026-12-06): buckets de tokens compartidos en PostgreSQL, claves HMAC, límites por origen y por cuenta/credencial/activación/código/operador, `Retry-After` y consumo de desafíos tras fallo terminal. Decisión 037 y DOC-500 actualizados; se añadió la migración `0002_rate_limit_buckets`.
- [x] Añadir y ejecutar pruebas automatizadas para permisos, clasificación, inmutabilidad, WebAuthn, tokens y migraciones. Evidencia (2026-12-06): 18 pasaron con pytest sobre SQLite temporal; `alembic check` de solo lectura en PostgreSQL local reportó cero operaciones pendientes. El test WebAuthn simula una prueba inválida y su consumo; la verificación criptográfica real queda para integración antes del despliegue.
- [ ] Implementar el aviso de privacidad y aceptación electrónica obligatoria antes de habilitar al paciente; registrar aceptación y fecha-hora. Mostrar también el descargo médico en la PWA. Alcance aprobado en Decisión 038; los flujos actuales aún crean al paciente con `consentimiento_expreso=false`.
- [x] Preparar revisión anotada del borrador de aviso y ARCO. Evidencia (2026-12-09): `docs/REVISION-ANOTADA-AVISO-PRIVACIDAD.md` separa lo respaldado por decisiones de las propuestas, discrepancias y validaciones pendientes. La revisión no aprueba los plazos, el procedimiento ARCO ni el aviso final.

- [x] Actualizar el índice maestro con un inventario fiel de los documentos presentes y sus estados. Queda decidir si se renombran los archivos heredados para que coincidan con sus títulos.
- [x] Añadir el encabezado que faltaba a M-005 y contrastar M-006 a M-010 del DOC-203 con DOC-302.
- [x] Aclarar los diagramas de `docs/DOC-300-BACKEND.md` para mostrar ambos clientes conectados a FastAPI y este a PostgreSQL.
- [x] Revisar y aprobar el alcance de `docs/DOC-302-FrontEnd`, `docs/DOC-400-ModeloDeDatos.md` y `docs/DOC-500-BASE-DATOS.md`. Aprobación explícita del responsable registrada el 2026-11-28, tras cerrar el alcance de nombre y cifras (Decisiones 034–035).
- [x] Mantener `docs/ROADMAP.md` alineado con el avance comprobado, las decisiones aprobadas y los pendientes operativos. El responsable aprobó el plan de dos etapas el 2026-12-06 (Decisiones 041 y 043); alojamiento y respaldos/recuperación se reservan para la etapa remota.

## Decisiones de producto y negocio pendientes

- [x] Definir selección del médico principal: tras el alta del paciente, ADMIN genera el token reutilizable de 12 meses; el paciente lo presenta en consulta y MEDICO autenticado registra la selección/cambio mediante POST /api/v1/medico/me/selecciones-medico-principal. ADMIN no establece la relación (Decisión 030).
- [x] Definir acceso de lectura del médico: todos los médicos activos dados de alta por ADMIN pueden consultar las cifras de cualquier paciente dado de alta.
- [x] Definir que ADMIN genera el token durante el primer ingreso/alta del paciente; el plazo de 12 meses inicia al generarlo. Puede reutilizarse. Esta regla reemplaza la revocación por inactividad y la vigencia anterior de 2 minutos.
- [x] Regla anterior de presentar/ingresar un token nuevo al revocarse, reemplazada por solicitud de reactivación del mismo token (Decisión 020 y 022).
- [x] Definir reactivación desde la app: la solicitud se agrega a la lista de tokens revocados del portal administrativo; el paciente ve “Solicitud enviada” mientras espera.
- [x] Definir resolución: ADMIN marca activo el mismo token asignado al paciente, reinicia su vigencia por 12 meses y la app refleja el estado activo con “Token nuevo disponible”.
- [x] Definir las rutas/API para solicitud, consulta de estado, lista ADMIN y reactivación del mismo token (Decisión 022 y DOC-500).
- [x] Definir reactivación: ADMIN puede reactivar el mismo token asignado al paciente; la vigencia se reinicia por 12 meses desde la reactivación.
- [x] Definir el acceso passwordless del paciente: passkey WebAuthn con activación/recuperación asistida en consulta, separada del token de selección del médico principal (Decisión 030; contrato DOC-500).
- [x] Especificar eventos, resultados y acceso de la auditoría del token; no registrar el valor secreto.
- [x] Definir retención inicial: eventos de ciclo de vida del token, 5 años; registros generales de seguridad, 12 meses (Decisión 023). La plataforma es externa al expediente clínico del médico (Decisión 029).
- [x] Acotar la consulta universal acordada: cifras/lecturas de cualquier paciente dado de alta para médicos activos dados de alta. No ampliar por inferencia a otros datos de ficha.
- [x] Precisar que el portal médico puede mostrar y buscar por el nombre del paciente junto con sus cifras. No amplía el acceso a otros datos de la ficha (Decisión 034).
- [x] Precisar la regla de color para sistólica aislada: con diastólica <90 mmHg, sistólica exactamente 140 = amarillo y >140 = rojo (corte entero inicial 141). Esta regla sustituye el rango de color anterior 140–159 amarillo/160+ rojo (Decisión 033).
- [x] Comparar y elegir la base de presión: se mantiene como base el protocolo inicial detallado del responsable del proyecto. El PAI IMSS 2025 usa para consultorio <120/70 como no elevada, 120–139/70–89 como limítrofe y ≥140/90 como HAS; no presenta los mismos grados y colores. Documentar el protocolo elegido como criterio del producto y no atribuir sus colores al PAI.
- [x] Definir la regla inicial de pulso: <50 = ROJO; el umbral es compartido por paciente y solo el médico principal puede modificarlo. No se definieron otros colores para pulso.
- [x] Definir combinación del estado general: si presión o pulso queda ROJO, el estado general es ROJO; un pulso ≥50 no cambia por sí solo el color de presión.
- [x] Registrar la validación clínica del protocolo inicial realizada por el responsable médico del proyecto (Decisión 032). Se prevé una revisión posterior con colegas; incorporar y documentar cualquier observación que genere cambios.
- [x] Conservar en cada lectura el estado calculado al momento de registrarla; cambios posteriores de umbrales no recalculan el historial.
- [x] Definir que la PWA muestra el estado de cada lectura; una vez elegida y validada la configuración inicial, el alta del paciente inicia con umbrales. Si falta una configuración (por ejemplo, datos heredados), se muestra SIN CLASIFICAR.
- [x] Definir la acción de la alerta roja: solo prioridad visual en el portal médico; sin mensajes al paciente ni notificaciones externas.
- [x] Definir el caso sin umbrales: guardar la lectura como SIN CLASIFICAR, sin semáforo ni alerta; debe contemplarse para pacientes legados o configuración faltante.
- [x] Consolidar el período inicial de 72 horas para “Sin Lecturas Recientes” entre DOC-203, DOC-302 y DOC-500.
- [x] Definir el alta activa: médico y paciente acuerdan en consulta usar la plataforma; si aceptan, el paciente registra su primera lectura ahí. Sin lectura inicial, el ingreso no se completa como paciente activo (Decisión 026).
- [x] Definir que el servidor asigna la hora al registrar y que el paciente no puede introducir una hora retroactiva.
- [x] Conservar `fecha_hora` y `creado_en`: ambas marcas se guardan en UTC; registrar también `zona_horaria_registro` para mostrar cada lectura en la zona local donde se capturó (Decisión 025).
- [x] Definir que ADMIN da de alta a médicos y pacientes; el paciente designa y cambia al médico principal con token.
- [x] Definir que `GET /umbrales` devuelve 200 con `configurada=false` y `umbrales=null` cuando todavía no existe configuración.
- [x] Elegir y documentar React + TypeScript, React Router v7 Framework Mode como SPA con Vite, npm workspaces para dos apps y cliente API compartido, y `vite-plugin-pwa` solo en la PWA. DOC-302; Decisión 031.
- [x] Definir que las lecturas son inmutables para todos los roles: no se editan ni eliminan; ante un error el paciente registra una nueva lectura (Decisión 024).
- [x] Definir el alcance global de eventos de `audit_log`: seguridad, administración, relación clínica, umbrales, creación/acceso de lecturas y tokens (Decisión 027).
- [ ] Definir e implementar el procedimiento operativo ARCO y el plazo de conservación de los registros de acceso asociados a pacientes. Los plazos legales de respuesta (20 días) y ejecución (15 días) están aprobados en la Decisión 046; los datos clínicos se conservan cinco años después de la baja (Decisión 045). Validar jurídicamente la aplicación antes de publicar/usar datos reales.
- [x] Definir al responsable del tratamiento como persona física y completar sus datos de contacto. Decisión 044; los datos completos quedan en la memoria del proyecto.
- [ ] Implementar el procedimiento ARCO y la política de conservación aprobada, e integrar los plazos y contacto del responsable en el aviso final antes de publicarlo/usar datos reales.
- [ ] Completar operación 24/7: objetivo aprobado 99.5% mensual (Decisión 040); elegir entre Vercel + Supabase, Railway y Render, y definir mantenimiento, respaldos/RPO, recuperación/RTO, monitoreo y atención de incidentes.

## Orden inicial sugerido

1. Resolver las discrepancias documentales y decisiones que bloquean el modelo de datos y la API.
2. Consolidar el modelo de datos y las migraciones.
3. Implementar autenticación y permisos.
4. Implementar registro y consulta de lecturas.
5. Construir historial y portal médico.
6. Añadir gráficas y alertas conforme a reglas aprobadas.

## Registro de avance

Las tareas cerradas se marcan con `[x]`. Añade evidencia breve al cerrar cada pendiente.
