# ROADMAP — Monitor de Presión Arterial

**Estado:** propuesta de trabajo; no equivale a aprobación del alcance ni de criterios clínicos.

## Fase 0 — Cerrar diseño antes de implementar

- Consolidar DOC-302, DOC-400, DOC-500 y la memoria del proyecto con las decisiones ya acordadas.
- Documentar los rangos detallados elegidos por el responsable como protocolo del producto, no como clasificación del PAI IMSS 2025; la validación clínica inicial fue confirmada por el responsable médico del proyecto (Decisión 032). Registrar y evaluar las observaciones de colegas cuando se realice la revisión prevista.
- Definir privacidad, consentimiento, acceso, auditoría, conservación y recuperación de los datos del proyecto para el lugar donde se prestará el servicio.
- Resolver las decisiones pendientes enumeradas en `agente/PENDIENTES.md`.
- Acordar los criterios de aceptación del MVP y aprobar este roadmap.

**Puerta de salida:** no iniciar implementación funcional hasta cerrar las decisiones de producto, modelo de datos y contrato API. La clasificación clínica se implementará conforme al protocolo validado por el responsable médico; los comentarios posteriores de colegas se evaluarán y documentarán al recibirse.

## Fase 1 — Base del sistema

- Elegir y documentar las tecnologías de frontend y la configuración del entorno de desarrollo.
- Establecer la estructura de aplicación FastAPI, PostgreSQL, configuración y migraciones.
- Implementar usuarios y roles; permitir que el paciente elija/cambie al médico principal mediante token y otorgar consulta de cifras a todos los médicos activos dados de alta por ADMIN.

## Fase 2 — Acceso y lecturas

- Implementar autenticación y permisos por rol; separar permiso de lectura universal para médicos del permiso de edición de umbrales reservado al principal.
- Implementar el registro de lecturas con marca de tiempo del servidor.
- Iniciar pacientes con la configuración clínica por defecto que se apruebe; los registros sin configuración quedan SIN CLASIFICAR, sin semáforo ni alerta.
- Implementar historial y vistas de detalle para paciente y médico.

## Fase 3 — Portal médico y seguimiento

- Implementar dashboard, listado, filtros y centro de alertas visuales.
- Implementar la configuración compartida por paciente, editable solo por el médico principal.
- Implementar gráficas conforme al contrato de datos acordado.

## Fase 4 — Preparación de operación

- Revisar seguridad y manejo de datos sensibles.
- Definir despliegue, respaldo, recuperación, monitoreo y soporte operativo.
- Cerrar manuales de instalación y operación antes de habilitar uso real.
