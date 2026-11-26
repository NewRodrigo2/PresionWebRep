# DOC-001 - CHULETA MAESTRA
Proyecto:
Monitor de Presión Arterial para Seguimiento Médico
Objetivo:
Permitir que pacientes registren manualmente su presión arterial y que los médicos puedan seguir múltiples pacientes desde una plataforma web.
Problema:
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
Filosofía:
- Simplicidad extrema.
- Registro en menos de 15 segundos.
- Botones grandes.
- Texto grande.
- Alto contraste.
Tecnologías aprobadas:
- Backend: FastAPI
- Base de datos: PostgreSQL
- Paciente: PWA
- Médico: Portal Web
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
Decisiones claves:
- Captura manual.
- Compatible con cualquier tensiómetro.
- Médico trabaja desde navegador.
- Sistema multipaciente.
