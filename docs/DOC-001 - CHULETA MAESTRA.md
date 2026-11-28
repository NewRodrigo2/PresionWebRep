# DOC-001 - CHULETA MAESTRA

Estado actual en Fase de Análisis y Diseño

Proyecto: Monitor de Presión Arterial para Seguimiento Médico,
Crear una plataforma propia para seguimiento de presión arterial.

Objetivo: Permitir que pacientes registren manualmente su presión arterial y que los médicos puedan seguir múltiples pacientes desde una plataforma web.

Filosofía del producto
La simplicidad es más importante que las funciones.
Objetivo: Registrar una medición en menos de 15 segundos.

El paciente:
    • Usa cualquier tensiómetro. 
    • Introduce los datos manualmente. 
    • Envia las mediciones a internet. 
El médico:
    • Accede mediante navegador web. 
    • Visualiza todos sus pacientes. 
    • Consulta gráficas e historiales. 
    • Detecta pacientes con cifras elevadas. 

Público objetivo
Pacientes
Especialmente:
    • Adultos mayores. 
    • Personas con poca experiencia tecnológica. 
    • Pacientes con hipertensión arterial. 
Médico
    • Médico familiar. 
    • Internista. 
    • Cardiólogo. 
    • Clínicas pequeñas. 


Problema: Los pacientes actualmente usan:
- Papel.
- WhatsApp.
- PDFs.
- Información dispersa.
Solución:
- Paciente captura datos.
- Servidor almacena datos.
- Médico consulta desde navegador.

Usuarios:
- Paciente.
- Médico.
- Administrador.

Reglas de diseño.
- Simplicidad extrema, pocos clics.
- Registro en menos de 15 segundos.
- Botones grandes.
- Texto grande.
- Alto contraste.
- No depender de Bluetooth.
- Funcionar con cualquier tensiómetro.

Tecnologías aprobadas:
- Backend: FastAPI
- Base de datos: PostgreSQL
- Paciente: PWA
- Médico: Portal Web responsive

Datos mínimos:
- Fecha
- Hora
- Sistólica
- Diastólica
- Pulso
Estados:
- Verde
- Amarillo
- Rojo
MVP:
- Login
- Registro de lecturas
- Historial
- Gráficas
- Dashboard médico
- Alertas visuales

No incluye:
- IA
- Bluetooth
- Chat
- Videollamadas
- PDFs automáticos

Estados visuales
- Verde: Control adecuado.
- Amarillo: Precaución.
- Rojo: Posible riesgo.
- Los valores exactos serán configurables por el medico.


Roles del sistema
Paciente
Puede:
    • Registrar lecturas. 
    • Consultar historial. 
    • Consultar gráficas. 
Médico
Puede:
    • Ver pacientes. 
    • Ver historial. 
    • Ver gráficas. 
    • ver alertas por paciente.
    • establecer alertas por paciente.

Administrador
Puede:
    • Crear médicos. 
    • Crear pacientes. 
    • Dar de alta médicos y pacientes; el paciente elige al médico principal con token.

Decisiones claves:
- Captura manual.
- Compatible con cualquier tensiómetro.
- Médico trabaja desde navegador.
- Sistema multipaciente.
MVP (Versión 1.0)
Incluye:
    • Login. 
    • Registro de presión. 
    • Historial. 
    • Gráficas. 
    • Listado de pacientes. 
    • Portal médico. 
    • Alertas visuales. 
No incluye:
    • IA. 
    • Chat. 
    • Videollamadas. 
    • Bluetooth. 
    • PDFs automáticos. 
    • Integración con dispositivos médicos. 

Modelo de datos aprobado
Tablas principales:
    • usuarios 
    • pacientes 
    • medicos 
    • asignaciones 
    • lecturas 
    • configuracion_alertas (configuración de presión compartida por paciente; la modifica el médico principal elegido por el paciente mediante token; todos los médicos activos pueden consultar cifras).

Decisiones importantes tomadas
✅ Se registrarán los datos manualmente.
✅ No se dependerá de una marca de tensiómetro.
✅ El médico utilizará navegador web.
✅ El sistema estará orientado a múltiples pacientes.
✅ Se priorizará la facilidad de uso sobre la cantidad de funciones.
✅ Se comenzará con un MVP pequeño y funcional.
