# ROADMAP — Monitor de Presión Arterial

**Estado:** aprobado como plan de trabajo por el responsable el 2026-12-06. El trabajo se divide en dos etapas: terminar y verificar el sistema en esta computadora y, después, crear y preparar el entorno remoto. La aprobación no incorpora requisitos adicionales ni sustituye las decisiones de `docs/MEMORIA-PROYECTO.md`.

## Alcance de referencia

El MVP aprobado en DOC-302, DOC-400 y DOC-500 comprende una PWA de paciente y un portal médico/administrativo que consumen una API FastAPI con PostgreSQL. Incluye autenticación por roles, passkeys para pacientes, captura manual e inmutable de lecturas, historial, gráficas, consulta multipaciente y alertas visuales según el protocolo clínico aprobado. El correo del paciente es opcional (Decisión 039). No incluye edición/borrado de lecturas, notificaciones clínicas ni captura offline.

## Etapa 1 — Terminar el proyecto en esta computadora

**Objetivo:** completar el desarrollo y verificar los flujos localmente, sin depender de un hosting remoto ni usar datos reales de pacientes.

### Avance existente

- Backend FastAPI, modelos y migraciones PostgreSQL implementados; la base PostgreSQL local está en Alembic `head`.
- PWA y portal médico/administrativo implementados en React + TypeScript.
- Suite inicial de 18 pruebas aprobada y ejecutada sobre una base SQLite temporal; `alembic check` en PostgreSQL local no detectó cambios de esquema.
- Dependencias `email-validator==2.4.0` y `tzdata==2026.6` fijadas en `backend/requirements.txt` e instaladas localmente.

### Trabajo pendiente local

1. Implementar en la PWA el aviso de privacidad, su aceptación electrónica obligatoria y el descargo aprobado; registrar la aceptación y su fecha-hora.
2. Completar el cableado y la verificación local de PWA, portal, API y PostgreSQL, usando exclusivamente datos de prueba.
3. Ampliar las pruebas: completar una ceremonia WebAuthn válida, verificar flujos integrados y correr las migraciones en una base PostgreSQL de prueba aislada.
4. Resolver advertencias y fallos encontrados durante la verificación, manteniendo el comportamiento alineado con DOC-302, DOC-400 y DOC-500.
5. Documentar cómo iniciar y detener los servicios locales y cómo preparar una base limpia de pruebas.

**Criterio de salida:** PWA, portal y backend funcionan juntos en esta computadora; los flujos de autenticación, alta/recuperación, lecturas, permisos, historial, gráficas, umbrales, tokens y consentimiento están verificados con datos de prueba; las migraciones funcionan desde una base PostgreSQL de prueba vacía; y los pasos locales están documentados.

## Etapa 2 — Crear y preparar el entorno remoto

**Objetivo:** desplegar la aplicación para que sea accesible por internet, sin habilitar uso real hasta cumplir las condiciones de privacidad y operación.

1. Elegir proveedor y distribución de componentes entre Vercel + Supabase, Railway y Render.
2. Definir frecuencia y retención de respaldos, pérdida máxima de datos aceptable (RPO), tiempo de recuperación (RTO) y probar restauración.
3. Cambiar la contraseña de pgAdmin4 antes de migrar desde esta computadora a un servidor diferente al local.
4. Crear la base remota y aplicar migraciones; configurar secretos, HTTPS, dominio, CORS, proxies confiables, y `WEBAUTHN_RP_ID`/`WEBAUTHN_ORIGIN` para el dominio final.
5. Configurar monitoreo, alertas, atención de incidentes y medición del objetivo aprobado de 99.5% de disponibilidad mensual.
6. Antes del uso real, implementar el procedimiento ARCO, definir la conservación de registros de acceso asociados a pacientes, validar jurídicamente la aplicación de los plazos aprobados en las Decisiones 045–046 e integrar en el aviso final los datos del responsable de la Decisión 044.
7. Ejecutar pruebas de humo y restauración en el entorno remoto; después habilitar pacientes solo cuando las condiciones anteriores estén satisfechas.

**Criterio de salida:** entorno remoto documentado, asegurado y restaurable; disponibilidad medida; privacidad y consentimiento listos para el uso previsto. Elegir proveedor y fijar objetivos de respaldo/recuperación permanecen pendientes hasta esta etapa.

## Decisiones y límites vigentes

- El objetivo aprobado es 99.5% de disponibilidad mensual (Decisión 040).
- La selección de alojamiento y los objetivos/procedimientos de respaldo y recuperación no están decididos.
- Los plazos ARCO están definidos en la Decisión 046 y la conservación de datos clínicos por cinco años tras la baja en la Decisión 045; siguen pendientes el procedimiento ARCO operativo y la retención de accesos. El responsable y su contacto están definidos (Decisión 044); falta integrarlos en el aviso final.
- No se utilizarán datos reales de pacientes para terminar las pruebas locales.
- La app no estará disponible desde otros dispositivos mientras solo funcione en `localhost`; el acceso remoto corresponde a la etapa 2.

Los pendientes se mantienen separados de los requisitos aprobados en `agente/PENDIENTES.md`.
