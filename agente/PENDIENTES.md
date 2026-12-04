# Pendientes del proyecto

Las prioridades son sugeridas para ordenar la revisión. Una propuesta no equivale a una decisión aprobada.

## Alineación de implementación con requisitos aprobados

- [x] Alinear la base del backend con DOC-400 y DOC-500: autenticación/roles, lecturas autenticadas e inmutables, hora asignada por servidor, auditoría, passkeys, tokens, umbrales aprobados y rutas de consulta. Evidencia: modelos, esquemas, servicios y endpoints bajo `backend/app/`; revisión estática de sintaxis completada el 2026-12-03. No se ejecutaron pruebas ni migraciones por instrucción del responsable.
- [ ] Revisar y conciliar la base de datos existente antes de aplicar Alembic. La migración inicial solo crea el esquema en una base vacía y se detiene si encuentra tablas sin historial de migraciones; no se inspeccionó ni modificó la base local.
- [ ] Instalar y fijar las dependencias declaradas (`email-validator`, `tzdata`) en el entorno de desarrollo/despliegue y verificar el arranque cuando se autoricen pruebas.
- [ ] Migrar la PWA existente de HTML/JavaScript al stack aprobado React + TypeScript, React Router v7 Framework Mode SPA, Vite, npm workspaces y cliente API compartido.
- [ ] Implementar en la PWA las pantallas aprobadas de historial, gráficas y cuenta; hoy están disponibles activación/passkey, registro de lectura y estado/solicitud del token.
- [ ] Crear los portales visuales médico y administrativo conforme a DOC-203/DOC-302. Hay endpoints backend parciales, pero no existe la app del portal.
- [ ] Confirmar con el responsable del proyecto si reingresar contraseña ADMIN y emitir un JWT de cinco minutos satisface el requisito aprobado de autenticación reforzada para reactivar tokens; dejar constancia como decisión antes de producción.
- [ ] Implementar límites de frecuencia para autenticación y activación/recuperación passkey, incluyendo las respuestas 429 previstas por el contrato.
- [ ] Cuando el responsable lo autorice, añadir y ejecutar pruebas automatizadas para permisos, clasificación, inmutabilidad, WebAuthn, tokens y migraciones. En esta tarea no se ejecutaron pruebas, según instrucción explícita.

- [x] Actualizar el índice maestro con un inventario fiel de los documentos presentes y sus estados. Queda decidir si se renombran los archivos heredados para que coincidan con sus títulos.
- [x] Añadir el encabezado que faltaba a M-005 y contrastar M-006 a M-010 del DOC-203 con DOC-302.
- [x] Aclarar los diagramas de `docs/DOC-300-BACKEND.md` para mostrar ambos clientes conectados a FastAPI y este a PostgreSQL.
- [x] Revisar y aprobar el alcance de `docs/DOC-302-FrontEnd`, `docs/DOC-400-ModeloDeDatos.md` y `docs/DOC-500-BASE-DATOS.md`. Aprobación explícita del responsable registrada el 2026-11-28, tras cerrar el alcance de nombre y cifras (Decisiones 034–035).
- [x] Redactar una propuesta de fases y entregables en `docs/ROADMAP.md`; pendiente de aprobación.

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
- [ ] Confirmar antes de producción, con asesoría legal/privacidad, los plazos y obligaciones de conservación aplicables a datos de salud y registros de acceso generados en esta plataforma externa. El médico conserva su expediente en su propio sistema; esa separación de producto no determina por sí sola las obligaciones legales de PresionWeb.
- [ ] Aclarar el alcance operativo de “disponible 24/7” (despliegue, respaldo, monitoreo y recuperación).

## Orden inicial sugerido

1. Resolver las discrepancias documentales y decisiones que bloquean el modelo de datos y la API.
2. Consolidar el modelo de datos y las migraciones.
3. Implementar autenticación y permisos.
4. Implementar registro y consulta de lecturas.
5. Construir historial y portal médico.
6. Añadir gráficas y alertas conforme a reglas aprobadas.

## Registro de avance

Las tareas cerradas se marcan con `[x]`. Añade evidencia breve al cerrar cada pendiente.
