MEMORIA_PROYECTO.md
Consejo de proyecto: guarda este archivo como la "fuente de verdad" historica. Cada vez que tomemos una decision importante, anadiremos una nueva entrada "DecisiÃ³n XXX" sin modificar las anteriores, para conservar el contexto y la trazabilidad

Proyecto
Monitor de Presión Arterial para Seguimiento Médico

Propósito del documento
Registrar todas las decisiones relevantes del proyecto para comprender:
    • Qué se decidió. 
    • Por qué se decidió. 
    • Cuándo se decidió. 
    • Qué impacto tiene la decisión. 
Este documento es la memoria histórica oficial del proyecto.

Sesión 001
Fecha: 2026-11-25
Situación inicial
Se investigaron aplicaciones existentes para registrar presión arterial.
Requisitos detectados:
    • El paciente ya dispone de tensiómetro. 
    • No se desea comprar dispositivos Bluetooth. 
    • La captura de datos será manual. 
    • El médico quiere consultar la información desde una página web. 
    • El médico no desea recibir PDFs individuales por paciente. 
    • El médico necesita seguimiento simultáneo de múltiples pacientes. 

Decisión 001
Nombre
Captura manual de lecturas.
Descripción
Las mediciones serán introducidas manualmente por el paciente.
Motivo
Permitir el uso de cualquier tensiómetro existente.
Impacto
    • Sin dependencia de fabricantes. 
    • Sin dependencia de Bluetooth. 
    • Menor coste para el paciente. 
Estado
APROBADA

Decisión 002
Nombre
Sistema multipaciente.
Descripción
La plataforma estará diseñada para que un médico gestione múltiples pacientes desde un único panel.
Motivo
Resolver una necesidad real del profesional sanitario.
Impacto
    • Necesidad de panel médico. 
    • Necesidad de asignación médico-paciente. 
Estado
APROBADA

Decisión 003
Nombre
Portal médico web.
Descripción
El médico utilizará un navegador web.
Motivo
Evitar instalaciones y facilitar el acceso desde cualquier dispositivo.
Impacto
    • Compatible con Windows. 
    • Compatible con macOS. 
    • Compatible con tablets. 
    • Compatible con móviles. 
Estado
APROBADA

Decisión 004
Nombre
No utilizar PDFs como método principal.
Descripción
El sistema almacenará la información en línea para consulta directa.
Motivo
El médico no quiere gestionar archivos individuales.
Impacto
    • Necesidad de centralización de datos. 
    • Necesidad de dashboard médico. 
Estado
APROBADA

Decisión 005
Nombre
Priorizar simplicidad extrema.
Descripción
La aplicación estará optimizada para personas con poca experiencia tecnológica.
Motivo
Facilitar la adopción por adultos mayores.
Impacto
    • Botones grandes. 
    • Texto grande. 
    • Pocas pantallas. 
    • Menos clics. 
Estado
APROBADA

Decisión 006
Nombre
Arquitectura tecnológica inicial.
Descripción
Tecnologías seleccionadas para el MVP.
Componentes
Backend:
    • Python 
    • FastAPI 
Base de datos:
    • PostgreSQL 
Aplicación paciente:
    • PWA 
Portal médico:
    • Aplicación web responsive 
Motivo
Rapidez de desarrollo y facilidad de mantenimiento.
Estado
APROBADA

Documentación creada
DOC-001
Chuleta Maestra
Estado: COMPLETADO

DOC-100
PRD (Product Requirements Document)
Estado: COMPLETADO

DOC-101
Historias de Usuario
Estado: COMPLETADO

DOC-102
Casos de Uso
Estado: COMPLETADO

Modelo funcional aprobado
Actores:
    • Paciente 
    • Médico 
    • Administrador 

Datos mínimos por lectura:
    • Fecha 
    • Hora 
    • Sistólica 
    • Diastólica 
    • Pulso 

Estados del paciente:
    • Verde 
    • Amarillo 
    • Rojo 

Alcance del MVP
Incluido:
    • Login 
    • Registro de lecturas 
    • Historial 
    • Gráficas 
    • Dashboard médico 
    • Portal multipaciente 
    • Alertas visuales 

Excluido:
    • IA 
    • Bluetooth 
    • Chat 
    • Videollamadas 
    • Integración con dispositivos médicos 
    • Integración con hospitales 
    • Notificaciones avanzadas 

Próximos documentos
    1. DOC-202 Wireframes Paciente 
    2. DOC-203 Wireframes Médico 
    3. DOC-300 Arquitectura General 
    4. DOC-400 Modelo Entidad-Relación 
    5. DOC-500 Diseño de API 

Regla de trabajo acordada
Toda nueva propuesta deberá evaluarse respecto a:
    • Simplicidad para el paciente. 
    • Valor para el médico. 
    • Compatibilidad con el MVP. 
    • Coste de implementación. 
    • Impacto sobre el alcance del proyecto. 
Las decisiones futuras deberán registrarse en este documento antes de iniciar su implementación.
