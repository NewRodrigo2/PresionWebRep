DOC-102
Casos de Uso
Sistema de Monitorización de Presión Arterial
Versión: 1.0
Estado: Aprobado

1. Objetivo
Definir las interacciones entre los actores del sistema y las funcionalidades disponibles.

2. Actores
Paciente
Persona que registra manualmente sus mediciones de presión arterial.

Médico
Profesional sanitario que supervisa la evolución de sus pacientes.

Administrador
Usuario responsable de la gestión operativa del sistema.

3. Diagrama Conceptual de Actores
Paciente ↓ Registra lecturas
Médico ↓ Consulta pacientes y lecturas
Administrador ↓ Da de alta médicos y pacientes

4. Casos de Uso del Paciente

CU-001 Iniciar Sesión
Actor principal
Paciente
Objetivo
Acceder al sistema.
Flujo principal
    1. El paciente abre la aplicación. 
    2. Inicia sesión con su passkey WebAuthn; si aún no tiene una, completa la activación de un solo uso iniciada por MEDICO o ADMIN en consulta.
    3. El sistema valida la identidad y muestra la pantalla principal.
Resultado
Paciente autenticado con passkey WebAuthn. La passkey se activa mediante proceso asistido en consulta y es independiente del token que el paciente entrega al médico para designarlo principal.

CU-002 Registrar Lectura
Actor principal
Paciente
Objetivo
Registrar una medición de presión arterial.
Flujo principal
    1. El paciente abre la pantalla principal. 
    2. Introduce:
        ◦ Sistólica 
        ◦ Diastólica 
        ◦ Pulso
    3. Pulsa "Guardar Lectura". 
    4. El sistema valida los datos. 
    5. El servidor asigna fecha_hora en UTC y conserva la zona local de captura para mostrar la hora correspondiente al lugar donde se registró.
    6. El sistema almacena la lectura. 
    7. El sistema muestra alerta si los valores no son normales
Resultado
Lectura disponible para el médico.
Reglas
    • Sistólica obligatoria. 
    • Diastólica obligatoria. 
    • Pulso obligatorio. 
    • Se conservan fecha_hora (instante asignado por el servidor), creado_en (creación técnica de la fila) y zona_horaria_registro (zona local al capturar).
    • La lectura se vuelve inmutable después de guardarse; ningún usuario puede editarla ni eliminarla.
    • Si el paciente detecta un error, registra una nueva lectura. El registro original permanece en el historial.

CU-003 Consultar Historial
Actor principal
Paciente
Objetivo
Visualizar mediciones anteriores.
Flujo principal
    1. Selecciona "Historial". 
    2. El sistema recupera lecturas. 
    3. Muestra listado cronológico. 
Resultado
Historial visible.

CU-004 Consultar Gráficas
Actor principal
Paciente
Objetivo
Visualizar tendencias.
Flujo principal
    1. Selecciona "Gráficas". 
    2. Elige período. 
    3. El sistema genera la gráfica. 
Resultado
Visualización de evolución.

CU-005 Elegir o Cambiar Médico Principal
Actor principal
Paciente
Objetivo
Elegir quién puede modificar los umbrales compartidos de presión.
Flujo principal
    1. En consulta, MEDICO o ADMIN verifica la identidad del paciente e inicia activación passkey de un solo uso (10 minutos).
    2. El paciente completa la activación en la PWA, crea la passkey, captura sus datos generales y obtiene sesión sin contraseña.
    3. Una vez registrado el paciente, ADMIN genera el token de selección; su vigencia de 12 meses comienza entonces.
    4. El paciente presenta el token al médico que elige; el MEDICO autenticado lo registra en la ruta de selección del principal.
    5. El paciente puede reutilizarlo para cambiar de médico principal mientras siga vigente.
Resultado
El nuevo médico queda como principal. Si el token está revocado, el paciente solicita su reactivación desde la app. La app registra la solicitud en una lista de solicitudes de tokens revocados del portal administrativo y muestra “Solicitud enviada” mientras ADMIN la atiende. ADMIN marca como activo el mismo token previamente asignado; al hacerlo, reinicia su vigencia por 12 meses desde la reactivación. La app del paciente refleja el token activo y muestra “Token nuevo disponible”.

5. Casos de Uso del Médico

CU-101 Iniciar Sesión
Actor principal
Médico
Objetivo
Acceder al panel clínico.
Flujo principal
    1. Introduce credenciales. 
    2. El sistema valida acceso. 
    3. Se carga el Dashboard. 
Resultado
Médico autenticado.

CU-102 Consultar Pacientes
Actor principal
Médico
Objetivo
Visualizar cifras de pacientes dados de alta. El paciente elige quién será su médico principal mediante token.
Flujo principal
    1. Accede al Dashboard. 
    2. El sistema carga pacientes. 
    3. Muestra:
        ◦ Nombre 
        ◦ Última lectura 
        ◦ Estado
Resultado
Listado de pacientes disponible.

CU-103 Consultar Detalle de Paciente
Actor principal
Médico
Objetivo
Analizar la evolución de un paciente.
Flujo principal
    1. Selecciona paciente. 
    2. El sistema muestra:
        ◦ Datos generales 
        ◦ Últimas lecturas 
        ◦ Gráficas
        
Resultado
Información clínica visible.

CU-104 Revisar Historial Completo
Actor principal
Médico
Objetivo
Consultar todas las mediciones registradas.
Flujo principal
    1. Abre la ficha del paciente. 
    2. Selecciona historial. 
    3. Visualiza registros completos. 
Resultado
Historial accesible.

CU-105 Revisar Alertas
Actor principal
Médico
Objetivo
Detectar pacientes prioritarios.
Flujo principal
    1. Accede al Dashboard. 
    2. El sistema calcula estados. 
    3. Muestra colores:
        ◦ Verde 
        ◦ Amarillo 
        ◦ Rojo
Resultado
Pacientes clasificados por prioridad.

CU-106 Configurar Umbrales
Actor principal
Médico
Objetivo
Personalizar límites clínicos.
Flujo principal
    1. Accede a configuración. 
    2. Introduce valores. 
    3. Guarda configuración. 
Resultado
Nuevos umbrales activos.

6. Casos de Uso del Administrador

CU-201 Crear Médico
Actor principal
Administrador
Objetivo
Registrar un profesional.
Flujo principal
    1. Introduce datos del médico. 
    2. Guarda registro. 
    3. El sistema crea la cuenta. 

CU-202 Crear Paciente
Actor principal
Administrador
Actor secundario
Paciente, quien captura sus datos generales en el primer ingreso.
Objetivo
Registrar los datos y credenciales iniciales del paciente.
Flujo principal
    1. El médico y el paciente acuerdan en consulta utilizar la plataforma.
    2. MEDICO o ADMIN verifica presencialmente la identidad e inicia activación passkey de un solo uso (10 minutos).
    3. El paciente completa la activación en la PWA, crea su passkey y captura sus datos generales.
    4. El paciente registra su primera lectura en esa consulta; ADMIN valida el alta y genera el token de selección, sin asignar contraseña.
    5. Inicia la vigencia de 12 meses del token desde su generación.
Resultado
Paciente dado de alta con token y primera lectura registrada, sin contraseña.
Regla
El alta activa de seguimiento se completa con la primera lectura. Un paciente que nunca ha registrado una lectura corresponde a un ingreso aún no completado y no se muestra como paciente activo del portal.

7. Casos de Uso Automáticos

CU-301 Registrar Fecha y Hora
Actor
Sistema
Objetivo
Garantizar trazabilidad.
Flujo
    1. Se recibe una lectura. 
    2. El sistema registra fecha y hora del servidor. 

CU-302 Calcular Estado
Actor
Sistema
Objetivo
Determinar prioridad clínica.
Flujo
    1. Analiza última lectura. 
    2. Compara con umbrales. 
    3. Asigna color correspondiente. 

CU-303 Mostrar Alertas
Actor
Sistema
Objetivo
Facilitar vigilancia médica.
Flujo
    1. Detecta valores fuera de rango. 
    2. Resalta visualmente al paciente. 

8. Alcance del MVP
Incluido en versión 1.0:
✅ Login
✅ Registro de lecturas
✅ Historial
✅ Gráficas
✅ Dashboard médico
✅ Gestión de pacientes
✅ Alertas visuales

Fuera del MVP
❌ Chat médico-paciente
❌ Mensajería interna
❌ Notificaciones Push
❌ Videollamadas
❌ Integración Bluetooth
❌ Inteligencia Artificial
❌ Integración con expedientes clínicos

Estado del Documento
Aprobado para diseño de Wireframes y Arquitectura.

