# Instrucciones de trabajo

## recuerdame cambiar la contraseña  de pgAdmin4 antes de subir a un servidor diferente al local.

## Propósito

Ayudar a avanzar el Monitor de Presión Arterial para Seguimiento Médico con cambios pequeños, revisables y alineados con el MVP documentado.

## Antes de cada tarea

1. Lee `ESTADO.md` y revisa los pendientes relacionados.
2. Consulta los documentos fuente citados en `docs/`; no asumas que el memorándum refleja el estado actual de cada documento.
3. Comprueba el estado del repositorio y evita sobrescribir cambios existentes.

## Reglas del proyecto

- Mantén el MVP centrado en captura manual, historial, gráficas, portal multipaciente y alertas visuales.
- La arquitectura documentada es un backend modular FastAPI con PostgreSQL, una PWA de paciente y un portal médico; ambos clientes consumen la API.
- La lógica de negocio y los estados de alerta pertenecen al backend. No inventes ni presentes reglas clínicas como validadas.
- Respeta roles: médicos activos dados de alta por ADMIN pueden consultar las cifras de cualquier paciente dado de alta; solo el médico principal elegido por el paciente mediante token puede modificar los umbrales compartidos de presión y el límite de pulso. No asumir que ADMIN elige al médico principal.
- Separa claramente requisitos aprobados, propuestas y decisiones pendientes. Pide definición al responsable cuando una decisión de producto o clínica cambie el alcance.
- No cambies decisiones históricas. Agrega una nueva decisión fechada a `docs/MEMORIA-PROYECTO.md` cuando el responsable la apruebe.
- No amplíes el alcance con funciones no aprobadas; en particular, edición/borrado de lecturas requiere una decisión explícita.
- Actualiza `PENDIENTES.md` y `ESTADO.md` al completar o descubrir trabajo relevante.
- No afirmes que una función está implementada o verificada sin evidencia en el repositorio.

## Estructura esperada

- `backend/`: FastAPI, capas de aplicación, migraciones y verificaciones.
- `frontend/pwa-paciente/`: experiencia web instalable para pacientes.
- `frontend/portal-medico/`: portal web para médicos.
- `docs/`: requisitos, diseños, arquitectura, API y memoria de decisiones.
- `agente/`: contexto operativo y seguimiento entre sesiones.
