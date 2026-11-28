# DOC-202
# Wireframes Funcionales - Aplicación Paciente
Versión: 1.0
Estado: Aprobado funcionalmente; el color depende de criterios clínicos validados.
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
# Acceso con Passkey
Objetivo:
Permitir acceso del paciente sin contraseña mediante passkey WebAuthn.
---
Elementos
Logo
Botón: CONTINUAR CON PASSKEY
Enlace de activación recibido en consulta: CREAR ACCESO
Ayuda: si perdió su acceso, solicite recuperación presencial con MEDICO o ADMIN.
---
Botones
- Continuar con Passkey
- Cerrar Sesión (cuando ya existe una sesión)
---
Validaciones
- Verificar desafío WebAuthn, origen, RP ID, firma y uso único
---
Acciones
Éxito:
→ Pantalla Principal
Error:
→ Mensaje genérico de acceso no validado, sin revelar si la cuenta existe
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
El estado mostrado en la PWA será el devuelto por el backend. El responsable eligió cargar su protocolo inicial de presión al dar de alta al paciente. Para sistólica aislada, cuando la diastólica es <90 mmHg: sistólica exactamente 140 = amarillo y >140 = rojo (corte entero inicial 141; Decisión 033). El pulso <50 es rojo; un pulso ≥50 no cambia por sí solo el color de presión. Si presión o pulso es rojo, el estado general es rojo. El responsable médico validó el protocolo inicial (Decisión 032); la revisión con colegas será posterior. Si no existe configuración, mostrar SIN CLASIFICAR. Cada lectura conserva el estado calculado al registrarse aunque cambien después los umbrales.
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
Cerrar Sesión
---
# P-008
# Recuperación de Acceso
Objetivo
No aplica el cambio de contraseña. El acceso es con passkey WebAuthn; la recuperación se realiza mediante verificación presencial por MEDICO o ADMIN y una nueva activación auditada.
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
✅ P-001 Acceso con Passkey
✅ P-002 Registro de Lectura
✅ P-003 Confirmación
✅ P-004 Historial
✅ P-005 Detalle Lectura
✅ P-006 Gráficas
✅ P-007 Mi Cuenta
P-008 Recuperar acceso del Paciente: MEDICO o ADMIN verifica presencialmente la identidad, genera activación temporal de passkey y se revocan credenciales anteriores después de completar la nueva inscripción.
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
