# Estado del proyecto

**Etapa:** análisis y diseño; no se encontró implementación de la aplicación.

## Dirección documentada

- Producto: registro manual de presión arterial para seguimiento médico multipaciente.
- La plataforma es una herramienta externa de consulta y extensión del equipo físico de medición; no sustituye ni forma parte del expediente clínico que el médico lleva en su propio sistema (Decisión 029).
- Stack frontend aprobado: React + TypeScript, React Router v7 Framework Mode en SPA, Vite, npm workspaces, cliente API compartido y `vite-plugin-pwa` solo para la PWA del paciente (Decisión 031). Versiones compatibles se fijarán al iniciar implementación; no se instalaron dependencias ni se creó código funcional.
- Backend: FastAPI modular, PostgreSQL, API REST versionada y control por roles.
- Clientes: PWA de paciente y portal web médico.
- Alcance previsto: autenticación, lecturas, historial, gráficas, asignaciones y alertas visuales.

## Estructura de trabajo

Ya existen carpetas iniciales para backend y frontend. Están vacías y contienen `.gitkeep`; todavía no hay código de aplicación ni dependencias configuradas.

## Observaciones para retomar

- `docs/ROADMAP.md` contiene una propuesta de fases; sigue pendiente de aprobación.
- `docs/MEMORIA-PROYECTO.md` es la fuente histórica de decisiones y ya está citada con ese nombre en el memorándum.
- Se añadió el encabezado que faltaba a M-005 en `docs/DOC-203-Wireframes-Funcionales-Portal Médico`; la pantalla y sus datos ya estaban en el documento.
- Se aclararon los diagramas de `docs/DOC-300-BACKEND.md` para mostrar ambos clientes conectados a través de FastAPI.
- DOC-203 y DOC-500 especifican 72 horas para “Sin Lecturas Recientes”. Médico y paciente acuerdan en consulta iniciar el seguimiento; si aceptan, ahí registran la primera lectura. Sin primera lectura, el ingreso aún no es un alta activa, así que no existe una fila normal de paciente activo sin lecturas.
- `docs/DOC-302-FrontEnd`, `docs/DOC-400-ModeloDeDatos.md` y `docs/DOC-500-BASE-DATOS.md` están aprobados por el responsable del proyecto; línea 10 de `agente/PENDIENTES.md` cerrada (Decisiones 034–035).
- En el primer ingreso, MEDICO o ADMIN verifica la identidad en consulta e inicia una activación passkey de un solo uso, válida 10 minutos. El paciente crea su passkey, captura sus datos generales y registra la primera lectura; después ADMIN genera el token reutilizable para elegir médico principal, sin crear contraseña. La vigencia de 12 meses corresponde al token de selección. Si se revoca, el paciente autenticado con passkey solicita reactivación; ADMIN activa el mismo token por otros 12 meses. MEDICO autenticado registra el token presentado por el paciente; ADMIN no elige al principal (Decisión 030).
- Todo médico activo dado de alta por ADMIN puede consultar las cifras/lecturas de cualquier paciente dado de alta; esta autorización no se extiende por inferencia a otros datos del perfil.
- El contrato API, los permisos y la auditoría para solicitud/reactivación están definidos en DOC-500 y las Decisiones 022–023. ADMIN requiere autenticación reforzada reciente; las respuestas del portal no incluyen el secreto del token. Los eventos de token se retienen cinco años y los registros generales de seguridad doce meses. Antes de producción se confirmará el plazo y tratamiento de conservación aplicable a datos de salud y accesos de esta plataforma externa; esto no cambia que el expediente clínico del médico reside en su propio sistema. No hay código funcional todavía.
- PACIENTE no tendrá contraseña y accede con passkey WebAuthn. Activación y recuperación asistidas requieren verificación presencial; MEDICO y ADMIN conservan acceso por contraseña.
- Las lecturas guardadas son inmutables para todos los roles. No hay edición ni borrado; un error de captura se atiende registrando una lectura nueva. La regla quedó en la Decisión 024 y en los contratos de API/modelo.
- Se conservan `fecha_hora` (instante UTC asignado por el servidor) y `creado_en` (marca técnica UTC); cada lectura guarda además `zona_horaria_registro` para mostrar la hora local donde se capturó. Decisión 025. La app no envía ni modifica horas de la lectura.
- El alcance global de auditoría quedó definido en la Decisión 027: seguridad, administración, cambios de relación/umbrales, alta y acceso médico a lecturas, y ciclo de tokens. Se registran metadatos e IDs, nunca cifras o secretos. La conservación de auditorías asociadas con datos de salud de esta plataforma externa sigue pendiente de revisión legal y de privacidad antes de producción.
- El responsable eligió mantener como base de presión el protocolo inicial detallado. El PAI IMSS 2025 fue comparado y tiene categorías distintas; no atribuir al PAI los grados y colores del protocolo de producto.
- Regla vigente de sistólica aislada (Decisión 033): con diastólica <90 mmHg, sistólica exactamente 140 = AMARILLO y >140 = ROJO (corte entero inicial 141); sustituye el rango de color anterior 140–159 amarillo/160+ rojo. El pulso tiene una regla inicial: <50 = ROJO; solo el médico principal puede modificar ese umbral compartido por paciente. No se han definido otros colores de pulso. El estado general es ROJO si presión o pulso es rojo; pulso ≥50 no altera por sí solo el color de presión. El responsable médico del proyecto confirmó la validación clínica del protocolo (Decisión 032); se prevé revisar el diseño con colegas e incorporar sus observaciones cuando estén disponibles.
- La clasificación clínica puede implementarse conforme al protocolo validado por el responsable médico del proyecto (Decisión 032). Las observaciones futuras de colegas se registrarán y evaluarán cuando se reciban.

Actualiza este resumen cuando haya cambios verificables.
