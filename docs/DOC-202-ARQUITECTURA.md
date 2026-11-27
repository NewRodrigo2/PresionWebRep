# DOC-202
# Wireframes Funcionales - Aplicación Paciente
Versión: 1.0
Estado: Aprobado
---
# Objetivo
Definir las pantallas de la aplicación del paciente para el MVP.
Principio rector:
"Registrar una lectura en menos de 15 segundos."
---
# Flujo General
Login
↓
Pantalla Principal
↓
Guardar Lectura
Opcional:
Pantalla Principal
↓
Historial
Pantalla Principal
↓
Gráficas
---
# Menú Principal
Opciones disponibles:
- Inicio
- Historial
- Gráficas
- Mi Cuenta
- Cerrar Sesión
---
# P-001
# Pantalla de Login
Objetivo:
Permitir acceso seguro al sistema.
---
Elementos
Logo
Correo Electrónico
[________________]
Contraseña
[________________]
[ INICIAR SESIÓN ]
---
Botones
- Iniciar Sesión
---
Validaciones
- Correo obligatorio
- Contraseña obligatoria
---
Acciones
Éxito:
→ Pantalla Principal
Error:
→ Mensaje de credenciales incorrectas
---
# P-002
# Pantalla Principal
Objetivo: Registrar una lectura rápidamente.
---
Diseño
Presión Sistólica
[ 120 ]
Presión Diastólica
[ 80 ]
Pulso
[ 72 ]
-------------------------
[ GUARDAR LECTURA ]
---
Características
- Pantalla limpia
- Sin información innecesaria
- Botón principal visible
- Compatible con adultos mayores
---
Validaciones
Sistólica:
80 - 300
Diastólica:
40 - 200
Pulso:
30 - 250
----------------------------------------------------
Acciones
Guardar Lectura
↓
Registro correcto
↓
Mensaje:
"Lectura registrada correctamente"

conviene sumar una regla lógica simple en backend/frontend para evitar errores de captura: que la sistólica sea mayor que la diastólica. 





---
# P-003
# Confirmación
Objetivo
Informar que la lectura fue guardada.
---
Diseño
✅
Lectura registrada correctamente
Última lectura:
128 / 82
Pulso: 72
[ NUEVA LECTURA ]
[ VER HISTORIAL ]
---
Acciones
Nueva Lectura
→ Pantalla Principal
Ver Historial
→ Historial
---------------------------------------
# P-004
# Historial
Objetivo: Consultar registros previos.
---
Diseño
Historial
--------------------------------
25/11/2026
128 / 82
Pulso 72
--------------------------------
24/11/2026
124 / 80
Pulso 70
--------------------------------
23/11/2026
130 / 84
Pulso 74
--------------------------------
Acciones
Seleccionar registro
↓
Ver detalle
---
Filtros
- Últimos 7 días
- Últimos 30 días
- Últimos 90 días
- Historico
---------------------------------------------
# P-005
# Detalle de Lectura
Objetivo: Ver una lectura específica.
---
Diseño
Fecha:
25/11/2026
Hora:
08:15
Sistólica:
128
Diastólica:
82
Pulso:
72
Estado:
VERDE
---
Acciones
Volver
---
# P-006
# Gráficas
Objetivo: Visualizar evolución.
---
Diseño
Gráfica presión sistólica
Gráfica presión diastólica
Gráfica pulso
---
Períodos
- 7 días
- 30 días
- 90 días
- Histórico
---
Acciones
Cambiar período
Actualizar gráfica
---
# P-007
# Mi Cuenta
Objetivo
Consultar información personal.
---
Campos
Nombre
Correo
Teléfono
Médico Asignado
Fecha Registro
---
Acciones
Cambiar Contraseña
Cerrar Sesión
---
# P-008
# Cambio de Contraseña
Objetivo
Permitir actualización segura.
---
Campos
Contraseña Actual
Nueva Contraseña
Confirmar Contraseña
---
Acciones
Guardar
Cancelar
---
Validaciones
- Mínimo 8 caracteres
- Coincidencia de contraseñas
---
# Guía Visual
Tamaño mínimo de fuente:
18 px
---
Botón principal:
Alto mínimo:
56 px
---
Contraste:
Alto
---
Colores
Verde:
Estado controlado
Amarillo:
Precaución
Rojo:
Atención prioritaria
---
# Pantallas MVP
Incluidas
✅ P-001 Login
✅ P-002 Registro de Lectura
✅ P-003 Confirmación
✅ P-004 Historial
✅ P-005 Detalle Lectura
✅ P-006 Gráficas
✅ P-007 Mi Cuenta
✅ P-008 Cambio de Contraseña
---
# Fuera del MVP
❌ Chat médico-paciente
❌ Notificaciones Push
❌ Mensajería interna
❌ Integración Bluetooth
❌ Videollamadas
❌ Inteligencia Artificial
---
# Resultado Esperado
Un paciente debe ser capaz de:
1. Abrir la aplicación.
2. Introducir tres valores.
3. Pulsar Guardar.
Tiempo objetivo:
Menos de 15 segundos.
