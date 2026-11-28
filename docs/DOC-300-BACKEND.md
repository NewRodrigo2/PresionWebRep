# DOC-300
# Arquitectura General del Sistema
Versión: 1.0
Estado: Aprobado
---
# Objetivo
Definir la arquitectura tecnológica de alto nivel para el Sistema de Monitorización de Presión Arterial.
Este documento describe:
- Componentes principales.
- Comunicación entre componentes.
- Responsabilidades de cada módulo.
- Tecnologías seleccionadas.
- Alcance de la versión MVP.
---
# Principios Arquitectónicos
## Simplicidad
La arquitectura debe ser comprensible y mantenible por un desarrollador individual.
---
## Escalabilidad Moderada
El sistema debe soportar:
- Decenas de médicos.
- Cientos de pacientes.
- Miles de lecturas.
Sin necesidad de rediseño arquitectónico.
---
## Independencia de Dispositivos
El sistema no dependerá de:
- Tensiómetros Bluetooth.
- Marcas específicas.
- Hardware propietario.
---
## Desarrollo Incremental
La arquitectura debe permitir:
- Liberar un MVP rápidamente.
- Incorporar nuevas funciones en futuras versiones.
---
# Arquitectura de Alto Nivel
```text
┌────────────────────┐       ┌────────────────────┐
│ PWA del paciente   │       │ Portal médico      │
└─────────┬──────────┘       └──────────┬─────────┘
          │ HTTPS / REST                │ HTTPS / REST
          └──────────────┬──────────────┘
                         ▼
                ┌──────────────────┐
                │ Backend FastAPI  │
                └────────┬─────────┘
                         │ SQL
                         ▼
                ┌──────────────────┐
                │   PostgreSQL     │
                └──────────────────┘
```
---
# Componentes del Sistema
## Aplicación Paciente


## Aplicación Paciente (PWA)
Responsabilidades:
- Ofrecer una interfaz web instalable (PWA) simple, de alto contraste, texto grande y botones amplios para adultos mayores.
- Capturar manualmente sistólica, diastólica y pulso en menos de 15 segundos.
- Validar rangos básicos en el cliente antes de enviar.
- Mostrar confirmación, historial, gráficas y datos de cuenta.
---
## Portal Médico (Web Responsive)
Responsabilidades:
- Proveer una interfaz web accesible desde navegador en PC, laptop y tablet sin instalaciones.
- Mostrar el dashboard multipaciente con conteos y alertas visuales (Verde, Amarillo, Rojo).
- Permitir filtrar pacientes, revisar ficha clínica, historial, gráficas y configurar umbrales.
---
## Backend (FastAPI)
Responsabilidades:
- Exponer la API REST consumida por la PWA del paciente y el portal médico.
- Autenticar usuarios y validar permisos según rol (Paciente, Médico, Administrador).
- Validar reglas de negocio y rangos de lecturas en el servidor.
- Calcular estados visuales (Verde, Amarillo, Rojo) y preparar series para gráficas y resúmenes.
---
## Base de Datos (PostgreSQL)
Responsabilidades:
- Almacenar de forma persistente usuarios, roles, asignaciones médico-paciente, lecturas y umbrales.
- Garantizar integridad referencial y trazabilidad temporal de las mediciones.
- Soportar consultas por paciente, rango de fechas y cálculo de estados clínicos.
---
## Gestión Operativa (Rol Administrador)
Responsabilidades:
- Dar de alta cuentas de médicos y pacientes.
- Asignar pacientes a médicos para mantener la organización multipaciente.
---
# Diagrama de Comunicación Actualizado
```text
┌────────────────────┐       ┌────────────────────┐
│ PWA del paciente   │       │ Portal médico      │
└─────────┬──────────┘       └──────────┬─────────┘
          │ HTTPS (REST)                │ HTTPS (REST)
          └──────────────┬──────────────┘
                         ▼
                ┌──────────────────┐
                │ Backend FastAPI  │
                └────────┬─────────┘
                         │ SQL
                         ▼
                ┌──────────────────┐
                │   PostgreSQL     │
                └──────────────────┘
```
