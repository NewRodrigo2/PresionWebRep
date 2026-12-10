# Estado del proyecto

**Etapa:** desarrollo local funcional parcial. El roadmap aprobado el 2026-12-06 ahora separa (1) terminar y verificar en esta computadora y (2) crear el entorno remoto. La suite inicial pasó; aún quedan integración local, consentimiento y pruebas ampliadas.

## Dirección documentada

- Producto: registro manual de presión arterial para seguimiento médico multipaciente.
- La plataforma es una herramienta externa de consulta y extensión del equipo físico de medición; no sustituye ni forma parte del expediente clínico que el médico lleva en su propio sistema (Decisión 029).
- Stack frontend aprobado: React + TypeScript, React Router v7 Framework Mode en SPA, Vite, npm workspaces, cliente API compartido y `vite-plugin-pwa` solo para la PWA del paciente (Decisión 031). La PWA y los portales visuales médico y administrativo están implementados; su integración local todavía requiere verificaciones ampliadas.
- Backend: FastAPI modular, PostgreSQL, API REST versionada y control por roles.
- Clientes: PWA de paciente y portal web médico.
- Alcance previsto: autenticación, lecturas, historial, gráficas, asignaciones y alertas visuales.

## Implementación parcial (revisión 2026-12-03)

- Backend: autenticación JWT por rol; login de MEDICO/ADMIN; activación, recuperación y autenticación passkey; generación/selección y reactivación de token; altas administrativas; registro e historial de lecturas; gráficas JSON; dashboard, filtros, alertas y consulta/configuración de umbrales médicos. Las rutas de lectura derivan el paciente del JWT; el servidor asigna `fecha_hora` y guarda zona horaria IANA.
- Semáforo centralizado usa los cortes aprobados 130/140, 85/90, corte de sistólica aislada 141 y pulso <50; guarda el estado calculado en cada lectura y devuelve SIN_CLASIFICAR si no existe configuración.
- Modelos backend alineados con el modelo aprobado: IDs BIGSERIAL/BIGINT, nombre/apellidos, perfil de paciente, credenciales públicas, asignaciones, configuración, auditoría y ciclo de tokens. No se incluye la biometría ni clave privada.
- Auditoría registra eventos y metadatos sin cifras clínicas, secretos de token, contraseñas ni JWT. La Decisión 036 aprobó que la reactivación de token satisface el requisito de autenticación reforzada reciente cuando ADMIN reingresa su contraseña y recibe un JWT de cinco minutos.
- Al cierre de la revisión del 2026-12-03, Alembic tenía esquema inicial para base vacía y todavía no se había ejecutado ni inspeccionado la base PostgreSQL local. La revisión del 2026-12-05 se registra abajo.
- PWA (al 2026-12-03): permitía activación/recuperación passkey, login, captura autenticada, estado y solicitud de reactivación del token. Seguían pendientes el historial, las gráficas y la cuenta; la app era HTML/JavaScript. No existían las apps visuales del portal médico y administrativo.
- Dependencias nuevas declaradas: `email-validator` y `tzdata`; no se instalaron. `backend/tests/` no contiene pruebas. No se ejecutaron pruebas ni se verificó ejecución con base de datos.

## Observaciones para retomar

- `docs/ROADMAP.md` fue aprobado como plan de dos etapas el 2026-12-06 (Decisiones 041 y 043): primero concluir el desarrollo local y luego preparar el entorno remoto. El proveedor y los objetivos de respaldos/recuperación quedan en la segunda etapa.
- `docs/MEMORIA-PROYECTO.md` es la fuente histórica de decisiones y ya está citada con ese nombre en el memorándum.
- Se añadió el encabezado que faltaba a M-005 en `docs/DOC-203-Wireframes-Funcionales-Portal Médico`; la pantalla y sus datos ya estaban en el documento.
- Se aclararon los diagramas de `docs/DOC-300-BACKEND.md` para mostrar ambos clientes conectados a través de FastAPI.
- DOC-203 y DOC-500 especifican 72 horas para “Sin Lecturas Recientes”. Médico y paciente acuerdan en consulta iniciar el seguimiento; si aceptan, ahí registran la primera lectura. Sin primera lectura, el ingreso aún no es un alta activa, así que no existe una fila normal de paciente activo sin lecturas.
- `docs/DOC-302-FrontEnd`, `docs/DOC-400-ModeloDeDatos.md` y `docs/DOC-500-BASE-DATOS.md` están aprobados por el responsable del proyecto; línea 10 de `agente/PENDIENTES.md` cerrada (Decisiones 034–035).
- En el primer ingreso, MEDICO o ADMIN verifica la identidad en consulta e inicia una activación passkey de un solo uso, válida 10 minutos. El paciente crea su passkey, captura sus datos generales y registra la primera lectura; después ADMIN genera el token reutilizable para elegir médico principal, sin crear contraseña. La vigencia de 12 meses corresponde al token de selección. Si se revoca, el paciente autenticado con passkey solicita reactivación; ADMIN activa el mismo token por otros 12 meses. MEDICO autenticado registra el token presentado por el paciente; ADMIN no elige al principal (Decisión 030).
- Todo médico activo dado de alta por ADMIN puede consultar las cifras/lecturas de cualquier paciente dado de alta; esta autorización no se extiende por inferencia a otros datos del perfil.
- El contrato API, los permisos y la auditoría para solicitud/reactivación están definidos en DOC-500 y las Decisiones 022–023. ADMIN requiere autenticación reforzada reciente; las respuestas del portal no incluyen el secreto del token. Los eventos de token se retienen cinco años y los registros generales de seguridad doce meses. El backend para solicitudes/reactivación se encuentra implementado y la interfaz A-001 se agregó el 2026-12-05. Antes de producción se confirmará el plazo y tratamiento de conservación aplicable a datos de salud y accesos de esta plataforma externa; esto no cambia que el expediente clínico del médico reside en su propio sistema.
- PACIENTE no tendrá contraseña y accede con passkey WebAuthn. Activación y recuperación asistidas requieren verificación presencial; MEDICO y ADMIN conservan acceso por contraseña.
- Las lecturas guardadas son inmutables para todos los roles. No hay edición ni borrado; un error de captura se atiende registrando una lectura nueva. La regla quedó en la Decisión 024 y en los contratos de API/modelo.
- Se conservan `fecha_hora` (instante UTC asignado por el servidor) y `creado_en` (marca técnica UTC); cada lectura guarda además `zona_horaria_registro` para mostrar la hora local donde se capturó. Decisión 025. La app no envía ni modifica horas de la lectura.
- El alcance global de auditoría quedó definido en la Decisión 027: seguridad, administración, cambios de relación/umbrales, alta y acceso médico a lecturas, y ciclo de tokens. Se registran metadatos e IDs, nunca cifras o secretos. La conservación de auditorías asociadas con datos de salud de esta plataforma externa sigue pendiente de revisión legal y de privacidad antes de producción.
- El responsable eligió mantener como base de presión el protocolo inicial detallado. El PAI IMSS 2025 fue comparado y tiene categorías distintas; no atribuir al PAI los grados y colores del protocolo de producto.
- Regla vigente de sistólica aislada (Decisión 033): con diastólica <90 mmHg, sistólica exactamente 140 = AMARILLO y >140 = ROJO (corte entero inicial 141); sustituye el rango de color anterior 140–159 amarillo/160+ rojo. El pulso tiene una regla inicial: <50 = ROJO; solo el médico principal puede modificar ese umbral compartido por paciente. No se han definido otros colores de pulso. El estado general es ROJO si presión o pulso es rojo; pulso ≥50 no altera por sí solo el color de presión. El responsable médico del proyecto confirmó la validación clínica del protocolo (Decisión 032); se prevé revisar el diseño con colegas e incorporar sus observaciones cuando estén disponibles.
- La clasificación clínica puede implementarse conforme al protocolo validado por el responsable médico del proyecto (Decisión 032). Las observaciones futuras de colegas se registrarán y evaluarán cuando se reciban.

Actualiza este resumen cuando haya cambios verificables.

## Revisión de base de datos local (2026-12-05)

- Se inspeccionó `presionweb` en PostgreSQL local antes de migrar: no tenía tablas de aplicación ni historial Alembic; por tanto, no había filas existentes que conciliar.
- La primera aplicación de `0001_esquema_inicial` detectó que el constraint de `activaciones_passkey` refería `vence_en` pero el modelo declaraba `expira_en`. Se alinearon el campo del modelo y sus usos en endpoints con DOC-400; Alembic aplicó después la revisión `0001_esquema_inicial`.
- Verificación: 13 tablas presentes, todas vacías; revisión Alembic en `head`; `alembic check` reporta cero operaciones pendientes y la comprobación directa del esquema terminó correctamente. `pytest` no encontró pruebas (directorio vacío).
- Decisión 039 (2026-12-06): el correo es opcional para PACIENTE y obligatorio para MEDICO/ADMIN. DOC-400 y DOC-500 quedaron alineados; el modelo y alta backend ya aceptaban pacientes sin correo. No requiere migración.

## Migración PWA (2026-12-05)

- El workspace npm en `frontend/` contiene `pwa-paciente`, `portal-medico` y el paquete compartido `shared/api-client`, con versiones directas fijadas en los manifiestos.
- Se migraron a React/TypeScript los flujos ya existentes de passkey, sesión, captura de lectura y solicitud/consulta de reactivación del token. En ese corte seguían pendientes historial, gráficas, cuenta y el portal médico funcional; se implementaron en las secciones posteriores de este estado.
- El plugin PWA está únicamente en la app paciente; precarga recursos estáticos y no configura caché de datos API ni captura offline.
- El servidor local de la PWA queda fijo en `http://localhost:5500`, que coincide con el origen CORS y WebAuthn configurado en el backend local.
- Verificación 2026-12-05: typecheck y build de producción correctos en ambas apps. El build PWA generó manifiesto y service worker. No hay pruebas automatizadas de frontend.

## Pantallas PWA de historial, gráficas y cuenta (2026-12-05)

- Se añadieron secciones autenticadas con navegación entre Registro, Historial, Gráficas y Mi cuenta.
- Historial consume `GET /api/v1/lecturas/me`, ofrece filtros 7/30/90 días y Todo, presenta fecha/hora local, cifras, estado calculado por backend y comentarios. Mantiene la inmutabilidad de lecturas.
- Gráficas consume `GET /api/v1/lecturas/me/graficas` por período y representa series de sistólica, diastólica y pulso en SVG adaptable, sin calcular estados clínicos.
- Mi cuenta consulta `GET /api/v1/auth/me` y muestra los datos básicos devueltos por el contrato, acceso mediante passkey, estado/vigencia del token, solicitud de reactivación si corresponde y cierre de sesión.
- Los datos se solicitan al backend al abrir cada sección; no se persisten en el service worker ni se introduce captura offline.
- No se ejecutaron pruebas ni verificaciones automatizadas en esta tarea.

## Portales médico y administrativo (2026-12-05)

- Portal médico React: acceso MEDICO, dashboard, listado/búsqueda/filtros de pacientes, detalle limitado a nombre y cifras aprobadas, historial, gráficas con líneas de umbrales del backend, alertas, consulta/actualización protegida de umbrales, perfil con datos disponibles y cambio de contraseña.
- Portal administrativo por rol dentro del workspace del portal: acceso ADMIN y pantalla A-001 de solicitudes de reactivación, manteniendo las dos aplicaciones frontend aprobadas. La resolución requiere reingresar contraseña, usar el JWT de autenticación reforzada y reactiva el mismo token; la UI no recibe ni expone el secreto.
- El responsable confirmó el 2026-12-05 que reingresar contraseña ADMIN y emitir un JWT de cinco minutos cumple el requisito de autenticación reforzada para reactivar tokens (Decisión 036).
- Los dos portales consumen los endpoints disponibles mediante el paquete compartido `shared/api-client`. El frontend no calcula estados clínicos ni concede permisos; la API los valida.
- Se conserva el alcance de acceso del médico acordado: nombre y cifras/lecturas, sin ampliar a otros datos de ficha. Los campos de especialidad/correo no se simulan porque `/auth/me` no los devuelve.
- No se ejecutaron pruebas ni verificaciones automatizadas en esta tarea.

## Límites de frecuencia (2026-12-06)

- Se implementó un token bucket respaldado por PostgreSQL para compartir contadores entre workers sin añadir Redis. Las claves de cuenta, credencial, activación y código se protegen con HMAC; no se guardan esos identificadores en claro en la tabla.
- Login/step-up: 20 solicitudes por origen (una recarga/15 s) y 5 por cuenta/origen (una recarga/180 s). Login passkey: 10 opciones por origen (una/30 s); verificación: 20/origen (una/15 s) y 5 por credencial/origen (una/180 s).
- El personal puede emitir 30 activaciones/hora (una recarga/120 s); recuperación limita a 3 por paciente/24 h (una/8 h). Opciones de registro: 10/origen/5 min y 10/activación/10 min. Completar: 10/origen/5 min y 5/código/10 min. Los límites excedidos devuelven 429 con `Retry-After`.
- Los desafíos de registro se consumen tras un fallo terminal para que la misma prueba no se pueda reintentar; un fallo de duplicado revierte primero la transacción de alta y luego consume el desafío.
- Se añadió `backend/migrations/versions/0002_rate_limit_buckets.py` y se aplicó `alembic upgrade head` en la base local; Alembic informó la actualización de `0001_esquema_inicial` a `0002_rate_limit_buckets`. Los demás entornos deben aplicar la migración. No se ejecutaron pruebas ni verificaciones automatizadas en esta tarea.
- La clave de origen usa `request.client.host`; al desplegar detrás de proxy inverso se debe configurar una lista de proxies confiables antes de habilitar el uso de cabeceras forwarded.

## Privacidad, consentimiento y pendientes legales (2026-12-06)

- El responsable informa que los alcances legales generales del proyecto ya fueron validados por un abogado.
- Decisión 038: antes de habilitar el uso de la plataforma, el paciente debe aceptar electrónicamente el aviso de privacidad mediante casilla; no se registrará firma física. Debe conservarse evidencia de aceptación y fecha-hora.
- El modelo ya incluye `consentimiento_expreso` y `consentimiento_fecha`, pero los flujos de alta actuales guardan consentimiento falso y todavía no presentan el aviso ni bloquean el acceso. La implementación queda pendiente.
- También queda pendiente mostrar en la PWA un descargo visible: no es canal de emergencias ni expediente clínico oficial, no diagnostica ni prescribe automáticamente, y ante síntomas graves se debe buscar atención de urgencia.
- Decisión 044: el responsable del tratamiento será una persona física y sus datos de contacto están definidos en la memoria del proyecto. Aún falta incorporar el aviso y su aceptación; el proveedor sigue pendiente.
- Decisiones 045 y 046 (2026-12-09): los datos clínicos se conservarán cinco años después de la baja; el plazo para comunicar la determinación ARCO es de hasta veinte días y, si procede, hasta quince días para hacer efectivo el derecho. El procedimiento operativo ARCO y la conservación de registros de acceso asociados a pacientes siguen pendientes. La implementación requiere revisión jurídica final.
- Revisión del borrador (2026-12-09): `docs/REVISION-ANOTADA-AVISO-PRIVACIDAD.md` refleja las Decisiones 045–046, mantiene pendientes el procedimiento operativo, la retención de registros de acceso, el proveedor y la validación jurídica final. La revisión no sustituye un dictamen jurídico.

## Disponibilidad y alojamiento (2026-12-06)

- Decisión 040: objetivo de disponibilidad mensual aprobado en 99.5% (aprox. 3 h 36 min de indisponibilidad por mes de 30 días).
- Proveedores en evaluación: Vercel + Supabase, Railway y Render; no se ha elegido uno.
- “Manual” fue una errata, no un requisito. Pendiente elegir proveedor y definir mantenimiento, respaldos, pérdida de datos y recuperación aceptables, monitoreo y responsable de atención de incidentes.

## Pruebas automatizadas iniciales (2026-12-06)

- Se añadieron 18 pruebas pytest con SQLite temporal y aislado: cortes clínicos aprobados, correo opcional de paciente, permisos paciente/médico/ADMIN, edición de umbrales solo por el principal, hora asignada por servidor, rechazo de mutaciones de lecturas, consumo de desafío WebAuthn tras prueba inválida, reactivación de token con autenticación ADMIN reciente y rechazo de reautenticación vencida, y cadena de migraciones.
- Resultado: `18 passed`. Se reportaron dos advertencias de dependencias/configuración (deprecación de `httpx` con Starlette y `path_separator` no configurado en Alembic); no causaron fallos.
- `alembic check` de solo lectura contra PostgreSQL local terminó con “No new upgrade operations detected”.
- Se instalaron y fijaron `email-validator==2.4.0` y `tzdata==2026.6` en `backend/requirements.txt` y el entorno virtual local.
- Límite: los flujos HTTP de la suite usan SQLite temporal; el test de passkey simula una prueba criptográfica inválida para verificar el consumo del desafío. Falta verificar la ceremonia WebAuthn válida y transacciones/migraciones en un entorno PostgreSQL de prueba antes del despliegue.
