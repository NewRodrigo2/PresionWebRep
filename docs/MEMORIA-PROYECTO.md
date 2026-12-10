MEMORIA-PROYECTO.md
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

Regla de trabajo acordada
Toda nueva propuesta deberá evaluarse respecto a:
    • Simplicidad para el paciente. 
    • Valor para el médico. 
    • Compatibilidad con el MVP. 
    • Coste de implementación. 
    • Impacto sobre el alcance del proyecto. 
Las decisiones futuras deberán registrarse en este documento antes de iniciar su implementación.

Decisión 007
Fecha
2026-11-28
Nombre
Umbrales clínicos compartidos por paciente.
Descripción
Cada paciente tendrá una sola configuración de umbrales, definida según el protocolo de su médico. La configuración es compartida entre los médicos asignados; solo el médico principal designado podrá modificarla.
Motivo
Permitir que el seguimiento use un protocolo individual aunque el paciente tenga más de un médico asignado.
Impacto
    • La configuración se asocia al paciente, no a cada médico.
    • El modelo debe identificar un médico principal por paciente y restringirle la edición de umbrales.
    • ADMIN designa o cambia al médico principal al crear o modificar asignaciones.
    • Los valores y reglas clínicas requieren validación profesional antes de aprobarse o implementarse.
Estado
SUPERSEDIDA EN LA DESIGNACIÓN DEL MÉDICO PRINCIPAL POR LA DECISIÓN 013; se conserva como antecedente. Parámetros clínicos pendientes de validación.

Decisión 008
Fecha
2026-11-28
Nombre
Lectura sin umbrales configurados.
Descripción
El sistema acepta y guarda lecturas aunque el paciente aún no tenga umbrales configurados. En ese caso muestra el estado neutral “SIN CLASIFICAR”, sin semáforo ni alerta.
Motivo
No bloquear el registro de la medición y evitar asignarle un color sin una configuración clínica aprobada para ese paciente.
Impacto
    • La API y el dashboard representan pacientes sin clasificación.
    • Una lectura sin umbrales no se considera verde por defecto.
Estado
APROBADA.

Decisión 009
Fecha
2026-11-28
Nombre
Alerta roja visual para el médico.
Descripción
La alerta roja se destaca únicamente dentro del portal médico. No genera mensajes clínicos al paciente ni notificaciones externas.
Motivo
Mantener el MVP en alertas visuales para priorización médica.
Impacto
    • El portal médico lista y resalta las alertas rojas.
    • Cualquier mensaje o canal adicional requiere una decisión futura.
Estado
APROBADA.

Decisión 010
Fecha
2026-11-28
Nombre
Registrar la hora de recepción de la lectura.
Descripción
La hora de cada lectura la asigna el servidor cuando se registra. El paciente no podrá indicar ni ajustar una hora anterior.
Motivo
Usar un criterio uniforme de captura en el MVP.
Impacto
    • La API no acepta fecha_hora como dato de entrada del paciente.
    • La zona horaria de almacenamiento y la relación técnica entre fecha_hora y creado_en aún deben documentarse.
Estado
APROBADA.

Decisión 011
Fecha
2026-11-28
Nombre
Estado de lectura visible para el paciente.
Descripción
Cuando existan umbrales configurados y validados para el paciente, la PWA podrá mostrar el estado de cada lectura. Si aún no hay configuración, mostrará SIN CLASIFICAR. Las alertas prioritarias siguen siendo solo para el portal médico; no se envían notificaciones ni mensajes clínicos al paciente.
Motivo
Permitir que el paciente consulte el estado de sus registros sin convertir el MVP en un canal de alertas o indicaciones clínicas.
Impacto
    • La API entrega el estado calculado y la PWA lo presenta en detalle e historial.
    • La clasificación y sus valores deben validarse clínicamente antes de implementarse.
Estado
APROBADA.

Decisión 012
Fecha
2026-11-28
Nombre
Umbrales iniciales por paciente según protocolo mexicano compartido por el responsable del proyecto.
Descripción
Se mantiene como base del producto la propuesta inicial del responsable para presión en consultorio: óptima (<120 y <80, verde); normal (120–129 y/o 80–84, verde); normal alta/fronteriza (130–139 y/o 85–89, amarillo); HAS grado 1 (140–159 y/o 90–99, rojo); grado 2 (160–179 y/o 100–109, rojo); grado 3 (≥180 y/o ≥110, rojo). La regla vigente de color para sistólica aislada (Decisión 033) prevalece sobre el desglose anterior de la Decisión 014: con diastólica <90 mmHg, exactamente 140 = amarillo y >140 = rojo (corte entero inicial 141). El PAI IMSS 2025 se comparó: clasifica consultorio como no elevada (<120/70), limítrofe (120–139/70–89) y HAS (≥140/90), sin los mismos grados/colores. Los rangos y colores del producto se documentarán como protocolo elegido por el responsable, no como clasificación atribuida al PAI.
Motivo
Proveer una configuración inicial al dar de alta y permitir que el médico responsable la ajuste a la condición clínica y los factores de riesgo del paciente.
Impacto
    • El médico principal elegido por el paciente puede modificar los umbrales en la primera revisión y en consultas posteriores.
    • Los médicos restantes pueden ver la configuración, pero no modificarla.
    • La regla vigente de color para sistólica aislada fue aclarada por el responsable médico en la Decisión 033: con diastólica <90 mmHg, exactamente 140 = amarillo y >140 = rojo. La [GPC IMSS-076-08](https://www.imss.gob.mx/sites/all/statics/guiasclinicas/076GER.pdf) también indica clasificarla según el grado sistólico; se prevé revisión posterior con colegas.
    • La [NOM-030-SSA2-2009](https://dof.gob.mx/normasOficiales/4062/salud/salud.htm) citada fue cancelada en 2024. Se comparó el [PAI IMSS de Hipertensión Arterial Sistémica, octubre de 2025](https://www.imss.gob.mx/sites/all/statics/profesionalesSalud/investigacionSalud/historico/programas/02-pai-hipertension-arterial-sistemica.pdf), y el responsable eligió mantener su protocolo inicial como base del producto; sus rangos y colores no se atribuyen al PAI.
    • El pulso tiene una sola clasificación inicial: <50 = ROJO. El umbral es compartido por paciente y solo el médico principal puede modificarlo. No se definieron otros colores para pulso. El responsable médico del proyecto validó el protocolo inicial (Decisión 032); se prevé revisión posterior con colegas.
    • Las lecturas conservarán el estado calculado al registrarse; los cambios posteriores de umbrales no recalculan estados históricos.
Estado
BASE DE PRODUCTO ELEGIDA POR EL RESPONSABLE; detalles clínicos pendientes de confirmación.

Decisión 013
Fecha
2026-11-28
Nombre
Elección del médico principal por el paciente y consulta médica universal de cifras.
Descripción
En el primer ingreso, el paciente captura sus datos generales y ADMIN genera el token y la contraseña inicial. El paciente presenta el token en consulta al médico elegido para establecerlo como principal y puede reutilizarlo para cambiar de médico principal. La vigencia de 12 meses inicia cuando ADMIN genera el token. Si se revoca, el paciente debe presentar uno nuevo. ADMIN no designa al médico principal. Todos los médicos activos dados de alta por ADMIN pueden consultar las cifras de cualquier paciente dado de alta.
Motivo
Dar al paciente el control de quién ajusta la configuración compartida de presión, manteniendo accesibles las cifras para los médicos habilitados por ADMIN.
Impacto
    • La identidad del médico principal queda asociada al paciente por una acción del paciente validada mediante token; una sola relación principal puede estar vigente a la vez.
    • El médico principal puede modificar los umbrales de presión; los demás médicos pueden consultar las cifras.
    • En esta decisión el acceso se definió como cifras/lecturas; la identificación del paciente quedó precisada posteriormente en la Decisión 034.
    • ADMIN genera token y contraseña inicial en el primer ingreso del paciente; el token puede reutilizarse y dura 12 meses desde su generación, según la Decisión 019. Si se revoca, el paciente solicita su reactivación desde la app y ADMIN activa el mismo token, según la Decisión 020. Quedan por definir la ruta/API y los eventos/permisos de auditoría.
Estado
APROBADA; el alcance identificatorio y la mecánica técnica quedaron precisados posteriormente en las Decisiones 022 y 034.

Decisión 014
Fecha
2026-11-28
Nombre
Clasificación por color de hipertensión sistólica aislada.
Descripción
Regla histórica: cuando la presión diastólica se mantiene por debajo de 90 mmHg, se había definido 140–159 mmHg amarillo y 160 mmHg o más rojo. La regla de color vigente está en la Decisión 033 y sustituye este criterio.
Motivo
Aplicar el grado sistólico para distinguir la prioridad visual cuando la diastólica es <90 mmHg.
Impacto
    • Los límites de 140, 160 y 180 mmHg quedan comprendidos en el rango que inicia en cada límite.
    • Esta regla quedó incluida en el protocolo inicial validado por el responsable médico (Decisión 032); observaciones posteriores de colegas se evaluarán cuando se reciban.
    • La regla afecta los nuevos estados calculados; se mantiene la decisión de conservar el estado histórico guardado en cada lectura.
Estado
APROBADA COMO REGLA DEL PRODUCTO; validación del responsable médico registrada en la Decisión 032.

Decisión 015
Fecha
2026-11-28
Nombre
Vigencia del token de elección/cambio del médico principal.
Descripción
El token que el paciente presenta en consulta para elegir o cambiar a su médico principal inicialmente se definió con una vigencia de 2 minutos; esta regla quedó reemplazada por la Decisión 016.
Motivo
Limitar el período durante el cual el token presentado puede usarse para establecer la relación principal.
Impacto
    • La vigencia de 2 minutos fue reemplazada por la regla de 12 meses sin uso de la Decisión 016.
    • Emisión/renovación, qué cuenta como uso y auditoría siguen pendientes.
Estado
SUPERSEDIDA POR LA DECISIÓN 016.

Decisión 016
Fecha
2026-11-28
Nombre
Reutilización y vigencia por inactividad del token principal (supersedida).
Descripción
El token para elegir o cambiar al médico principal puede reutilizarse y permanecía vigente hasta 12 meses sin uso. La Decisión 019 reemplaza ese criterio por una vigencia fija de 12 meses desde el alta del paciente.
Motivo
Permitir que el paciente vuelva a presentar el token en consulta y retirar los tokens que permanezcan inactivos durante un período prolongado.
Impacto
    • El criterio de vencimiento por inactividad queda supersedido por la Decisión 019.
    • Falta precisar cómo se emite o entrega un token nuevo tras revocación o vencimiento.
    • La auditoría debe registrar eventos relevantes y resultados del ciclo del token sin guardar su valor secreto.
Estado
SUPERSEDIDA POR LA DECISIÓN 019.

Decisión 017
Fecha
2026-11-28
Nombre
Clasificación y edición del umbral de pulso.
Descripción
La única clasificación inicial de pulso es menor de 50 = ROJO. El umbral se comparte por paciente y solo el médico principal puede modificarlo. No se definieron otros colores para pulso.
Motivo
Establecer un criterio mínimo de pulso y limitar sus cambios al profesional responsable elegido por el paciente.
Impacto
    • La configuración de pulso deja de ser independiente por médico y pasa a ser compartida por paciente.
    • La API y el modelo de datos contemplan un único límite configurable, cuyo valor inicial es 50.
    • La combinación del estado general se define en la Decisión 018; esta decisión no asigna color a valores ≥50.
Estado
APROBADA COMO REGLA INICIAL DEL PRODUCTO; situación de validación actualizada por la Decisión 032.

Decisión 018
Fecha
2026-11-28
Nombre
Prioridad roja al combinar presión y pulso.
Descripción
El estado general de una lectura es ROJO si la clasificación de presión o la de pulso es ROJO. Por tanto, pulso rojo junto con presión amarilla produce estado general ROJO. Un pulso ≥50 no cambia por sí solo el color determinado por la presión.
Motivo
Mantener la prioridad roja cuando cualquiera de los dos indicadores activa ese nivel y evitar que un pulso sin clasificación propia modifique el estado de presión.
Impacto
    • La clasificación del pulso se mantiene en <50 = ROJO; no se crean colores para pulso ≥50.
    • La regla del estado general forma parte del protocolo validado por el responsable médico (Decisión 032); la revisión posterior con colegas está prevista.
Estado
APROBADA COMO REGLA DEL PRODUCTO; situación de validación actualizada por la Decisión 032.

Decisión 019
Fecha
2026-11-28
Nombre
Emisión del token en el primer ingreso y vigencia fija de 12 meses.
Descripción
En el primer ingreso, el paciente captura sus datos generales y ADMIN genera el token y la contraseña inicial. El paciente puede reutilizar el token en consulta para elegir o cambiar a su médico principal. La vigencia de 12 meses inicia cuando ADMIN lo genera. Si se revoca, el paciente debe presentar un token nuevo.
Motivo
Vincular la vigencia al alta inicial de la cuenta y permitir que el paciente reutilice su token durante ese período.
Impacto
    • La fecha de generación por ADMIN determina el vencimiento, en sustitución del cálculo por inactividad.
    • El paciente solicita la reactivación desde la app; la solicitud aparece en la lista de tokens revocados del portal ADMIN.
    • La auditoría registrará los eventos relevantes y sus resultados sin almacenar el token secreto.
Estado
APROBADA; ruta API y auditoría pendientes.

Decisión 020
Fecha
2026-11-28
Nombre
Solicitud y reactivación del token desde la aplicación.
Descripción
Cuando el token se revoque, el paciente solicitará su reactivación desde la app. La app registrará la solicitud en una lista de solicitudes de tokens revocados del portal administrativo y mostrará “Solicitud enviada” mientras ADMIN la atiende. ADMIN activará el mismo token asignado originalmente; su vigencia de 12 meses se reiniciará desde la reactivación. La app reflejará el estado activo y mostrará “Token nuevo disponible”.
Motivo
Permitir que el paciente restablezca la selección de médico principal mediante un token nuevo sin volver a crear su cuenta.
Impacto
    • La app debe mostrar el estado de token suspendido/revocado y permitir solicitar su reactivación.
    • La solicitud se registra en la lista de solicitudes de tokens revocados del portal ADMIN. Mientras espera, el paciente ve “Solicitud enviada”; cuando ADMIN reactiva el mismo token, la app muestra “Token nuevo disponible”.
    • Cada reactivación del token asignado al paciente reinicia su vigencia por 12 meses desde la fecha de reactivación.
    • La ruta/API, los permisos detallados y la auditoría quedan por definir.
Estado
APROBADA; contrato API y detalles operativos pendientes.

Decisión 021
Fecha
2026-11-28
Nombre
Portal administrativo para solicitudes y gestión de tokens.
Descripción
ADMIN puede abrir un portal administrativo para consultar tokens revocados y la lista de solicitudes registradas desde la app. El paciente solicita reactivación y ve “Solicitud enviada” mientras espera. ADMIN marca como activo el mismo token asignado originalmente; la app refleja ese estado y muestra “Token nuevo disponible”.
Motivo
Dar seguimiento operativo a las solicitudes de token y permitir a ADMIN resolver una revocación.
Impacto
    • La gestión administrativa de tokens corresponde a ADMIN.
    • Al reactivar, ADMIN conserva el mismo token asignado al paciente y reinicia su vigencia por 12 meses desde la reactivación.
    • Las rutas/API, los permisos detallados y la auditoría quedan por definir.
Estado
APROBADA; contrato técnico, permisos detallados y auditoría pendientes según el estado al aprobar la Decisión 021; el cierre está registrado en la Decisión 022.

Decisión 022
Fecha
2026-11-28
Nombre
Contrato API, permisos y auditoría para reactivar tokens.
Descripción
El paciente autenticado crea y consulta solo su propia solicitud mediante POST /api/v1/paciente/me/solicitudes-reactivacion-token y GET /api/v1/paciente/me/solicitudes-reactivacion-token/actual. Una solicitud pendiente se reutiliza para evitar duplicados. ADMIN lista pendientes mediante GET /api/v1/admin/solicitudes-token?estado=pendiente y reactiva el mismo token con POST /api/v1/admin/solicitudes-token/{solicitud_id}/reactivar. Esta acción exige rol ADMIN y autenticación reforzada reciente; activa el token, reinicia su vencimiento a 12 meses y resuelve la solicitud en una sola transacción. La app muestra “Solicitud enviada” y después “Token nuevo disponible”, que significa que el token existente está activo.
Motivo
Cerrar el contrato de integración entre PWA, portal ADMIN y backend, y limitar las acciones sensibles según el rol.
Impacto
    • El paciente no puede consultar ni solicitar cambios para otros pacientes; el identificador se deriva de su sesión.
    • Médicos no pueden crear solicitudes, consultar la cola ni reactivar tokens.
    • ADMIN ve datos mínimos de identidad y estado, no el valor secreto del token.
    • La auditoría registra actor/rol, paciente, solicitud, acción, resultado, hora UTC y vencimiento previo/nuevo cuando aplique; no registra secretos, JWT ni datos clínicos.
    • La auditoría solo es legible por personal operativo autorizado y no se expone en interfaces paciente, médico o ADMIN.
Estado
APROBADA; plazos iniciales definidos en la Decisión 023, con confirmación legal pendiente sobre si los eventos de token forman parte del expediente clínico.

Decisión 023
Fecha
2026-11-28
Nombre
Retención de auditoría de tokens y registros generales de seguridad.
Descripción
Conservar los eventos de ciclo de vida del token durante cinco años desde su creación y los registros generales de seguridad durante doce meses desde su creación. Los registros no incluyen secretos del token, credenciales, JWT ni datos clínicos y su acceso permanece restringido al personal operativo autorizado.
Motivo
Mantener evidencia suficiente para investigar solicitudes y reactivaciones, limitar a la vez la conservación de datos operativos a plazos definidos.
Impacto
    • La política distingue la auditoría de tokens de los registros generales de seguridad.
    • Antes de producción, asesoría legal debe confirmar si la auditoría de token forma parte del expediente clínico; si aplica, se ajustará el cómputo conforme a la regla pertinente, incluida NOM-004 cuando corresponda.
    • Los procesos deberán cubrir revisión periódica, archivo protegido y eliminación segura al finalizar el plazo, respetando bloqueos o requerimientos legales vigentes.
Estado
APROBADA COMO POLÍTICA INICIAL; clasificación legal de la auditoría de token por confirmar antes de producción.

Decisión 024
Fecha
2026-11-28
Nombre
Inmutabilidad de lecturas y corrección mediante nueva captura.
Descripción
Una lectura guardada no se puede editar ni borrar por ningún rol, incluido PACIENTE, MEDICO y ADMIN. Si el paciente detecta un error, debe registrar una nueva lectura. El registro original permanece intacto en el historial.
Motivo
Conservar la trazabilidad de las mediciones tal como fueron registradas y evitar modificaciones retrospectivas del historial.
Impacto
    • La API de lecturas solo ofrece creación y consulta; no se implementan rutas PUT, PATCH o DELETE.
    • La PWA y el portal médico no presentan controles para editar o borrar lecturas.
    • Las validaciones se realizan al capturar; una corrección se representa como una nueva fila, no como modificación de la anterior.
Estado
APROBADA.

Decisión 025
Fecha
2026-11-28
Nombre
Conservar timestamps y zona horaria local de captura.
Descripción
Cada lectura conserva `fecha_hora` y `creado_en`. `fecha_hora` es el instante de registro asignado por el servidor y almacenado en UTC; `creado_en` conserva la marca técnica UTC de creación de la fila. La lectura también registra `zona_horaria_registro`, con la zona local configurada al momento de captura, para presentar su hora en la zona donde se registró.
Motivo
Mantener el instante inequívoco de registro y la marca técnica de persistencia, a la vez que se respeta la zona local del paciente para mostrar su historial.
Impacto
    • La PWA envía el identificador de zona IANA local junto con la lectura; no envía una fecha/hora retroactiva ni puede editar las marcas asignadas por el servidor.
    • `fecha_hora` y `creado_en` se almacenan en UTC; la presentación local usa `zona_horaria_registro` guardada con cada lectura.
Estado
APROBADA.

Decisión 026
Fecha
2026-11-28
Nombre
Alta activa de seguimiento con primera lectura en consulta.
Descripción
El inicio del seguimiento ocurre cuando médico y paciente acuerdan en consulta usar la plataforma. Si ambos aceptan, el paciente registra ahí su primera lectura; el alta activa se completa con esa medición. Un ingreso sin primera lectura queda incompleto y no se presenta en el portal como paciente activo.
Motivo
Iniciar el seguimiento clínico con una medición disponible y evitar un estado normal de paciente activo sin lecturas.
Impacto
    • El flujo de alta, los casos de uso y las vistas de portal contemplan la primera lectura registrada en la consulta inicial.
    • El filtro “Sin Lecturas Recientes” se refiere a pacientes activos cuya última medición fue hace más de 72 horas; no resuelve un alta sin mediciones.
Estado
APROBADA.

Decisión 027
Fecha
2026-11-28
Nombre
Alcance global de eventos de auditoría.
Descripción
`audit_log` registra eventos de seguridad (autenticación exitosa/fallida, autenticación reforzada y denegaciones de permisos), administración de cuentas, cambios de médico principal, creación/modificación de umbrales, creación de lecturas, acceso médico a detalles/historial/gráficas y ciclo de vida de tokens.
Motivo
Permitir investigar accesos y cambios relevantes sin duplicar en los logs los datos clínicos ni secretos.
Impacto
    • Los eventos contienen actor/rol, paciente afectado cuando aplique, recurso/acción, resultado, fecha-hora UTC y `correlation_id`; pueden referenciar IDs de recursos y vencimiento previo/nuevo de token.
    • No se copian cifras de presión, valores de umbrales, contraseñas, token secreto, JWT/sesiones ni encabezados de autorización.
    • Los registros son append-only y solo personal operativo autorizado puede leerlos; no se exponen en las interfaces de paciente, médico o ADMIN.
    • Se conservan los plazos ya aprobados: token 5 años y seguridad general 12 meses. El plazo de auditoría clínica queda sujeto a revisión legal antes de producción.
Estado
APROBADA; plazo de retención de eventos clínicos pendiente de revisión legal antes de producción.

Decisión 028
Fecha
2026-11-28
Nombre
Acceso del paciente sin contraseña.
Descripción
El paciente no necesita ni recibe una contraseña para usar la PWA. ADMIN no genera contraseña de paciente. MEDICO y ADMIN conservan acceso con contraseña. El mecanismo alternativo de autenticación del paciente queda pendiente de definición y no se presume que el token para elegir médico sea también credencial de acceso.
Motivo
Eliminar la carga de recordar y administrar contraseñas para pacientes.
Impacto
    • `password_hash` queda nulo para PACIENTE y requerido para MEDICO/ADMIN.
    • El formulario de creación de paciente deja de pedir contraseña y la PWA elimina login y cambio de contraseña basados en contraseña.
    • La ruta y el método seguro para autenticar al paciente y emitir JWT deben definirse antes de implementar el acceso funcional a la PWA.
    • El pendiente de revisión/aprobación de DOC-302, DOC-400 y DOC-500 (línea 10) sigue abierto.
Estado
APROBADA; método de autenticación passwordless pendiente de decisión.

Decisión 029
Fecha
2026-11-28
Nombre
PresionWeb como plataforma externa de consulta al equipo de medición.
Descripción
PresionWeb es una herramienta externa de consulta y una extensión del equipo físico de medición de presión arterial. No forma parte del expediente clínico del médico ni sustituye su sistema de registro; el médico conserva su expediente en su propio sistema. La información generada en PresionWeb se consulta como seguimiento externo.
Motivo
Delimitar el producto y evitar presentarlo como expediente clínico o como reemplazo del sistema de registro profesional.
Impacto
    • La documentación de producto describe PresionWeb como plataforma externa de consulta.
    • Esta definición funcional no determina por sí sola las obligaciones legales de privacidad, protección y conservación de datos de salud tratados por PresionWeb.
    • Antes de producción se revisarán con asesoría legal/privacidad dichas obligaciones y los plazos aplicables a los datos de salud y registros de acceso.
Estado
APROBADA como definición del producto; revisión legal/privacidad de obligaciones de datos pendiente antes de producción.

Decisión 030
Fecha
2026-11-28
Nombre
Autenticación del paciente con passkey y separación del token de médico principal.
Descripción
El paciente no tendrá contraseña. En el primer ingreso, médico y paciente acuerdan usar la plataforma; MEDICO o ADMIN verifica presencialmente la identidad e inicia una activación ALTA de passkey, de un solo uso y válida 10 minutos. Al completarla, el paciente crea la passkey y captura sus datos generales; el backend crea la cuenta y emite una sesión para registrar la primera lectura en consulta. Después ADMIN genera el token reutilizable de selección y comienza su vigencia de 12 meses. La passkey WebAuthn es independiente de ese token. Si el paciente pierde el acceso, MEDICO o ADMIN verifica presencialmente su identidad e inicia una activación RECUPERACION; las passkeys previas se revocan al completar correctamente la nueva inscripción. MEDICO y ADMIN mantienen login con contraseña. El médico activo registra la selección/cambio del principal mediante POST /api/v1/medico/me/selecciones-medico-principal con el token presentado por el paciente; ADMIN no puede establecer la relación.
Motivo
Permitir acceso passwordless al paciente y evitar que el token de designación, reutilizable y vigente por 12 meses, sirva también para iniciar sesión.
Impacto
    • La API valida autenticación con WebAuthn y solo guarda credenciales públicas; no recibe ni conserva biometría o claves privadas.
    • Las activaciones y desafíos son temporales, de un solo uso y no se registran como secretos en audit_log.
    • El cambio del médico principal valida estado/vencimiento del token y actualiza la relación en una transacción, con auditoría sin el secreto.
    • La seguridad de activación/recuperación y los errores se registran para trazabilidad; retención de eventos asociados a pacientes sigue sujeta a revisión legal/privacidad pendiente.
Estado
APROBADA como diseño de producto/API; implementación funcional pendiente. La línea 10, abierta al momento de esta decisión, se cerró posteriormente mediante la Decisión 035.

Decisión 031
Fecha
2026-11-28
Nombre
Stack frontend para PWA y portal médico.
Descripción
Usar React con TypeScript en las dos aplicaciones. React Router v7 se configura en Framework Mode con SPA Mode (`ssr: false`) y Vite como herramienta de desarrollo/compilación; npm workspaces permite compartir un cliente API, tipos y estilos base manteniendo builds separados. La PWA usa `vite-plugin-pwa` para su manifiesto y service worker. Se usarán CSS Modules sin librería visual ni gestor global de estado al inicio. El service worker solo almacena recursos estáticos; no guarda respuestas API, lecturas, perfiles, credenciales ni tokens y no se admite captura offline/sincronización diferida.
Motivo
Mantener una sola tecnología para ambas interfaces, rutas estructuradas, compilaciones separadas y un conjunto pequeño de dependencias apropiado para el MVP.
Impacto
    • DOC-302 documenta stack, estructura propuesta y límites de caché/offline.
    • Las versiones estables compatibles entre React Router, Vite y `vite-plugin-pwa` se fijarán al iniciar la implementación.
    • Al momento de esta decisión, la elección no marcó como aprobado el alcance general de DOC-302, DOC-400 o DOC-500. La línea 10 se cerró posteriormente mediante la Decisión 035.
Estado
APROBADA; implementación funcional y aprobación documental general pendientes.

Decisión 032
Fecha
2026-11-28
Nombre
Validación clínica del protocolo inicial por el responsable médico del proyecto.
Descripción
El responsable del proyecto informa que es médico general certificado con 30 años de experiencia y valida clínicamente los umbrales y reglas de clasificación iniciales definidos para el producto. Esta validación permite continuar con la implementación conforme a las decisiones documentadas, sin requerir una validación clínica independiente como condición previa. El responsable prevé reunirse con colegas después de avanzar/terminar la aplicación y volver con sus observaciones; estas se registrarán y evaluarán como posibles cambios al protocolo.
Motivo
Reconocer la revisión profesional y decisión clínica del médico responsable del producto, y permitir avanzar mientras se reserva un ciclo posterior para comentarios de colegas.
Impacto
    • La validación clínica independiente deja de ser un bloqueo previo a la implementación.
    • DOC-400, PENDIENTES.md, ESTADO.md, ROADMAP.md y MEMORANDUM.md deben reflejar que el responsable médico valida el protocolo inicial.
    • Las observaciones futuras de colegas no se presumirán ni se registrarán como aprobación; se documentarán al recibirse y cualquier cambio aprobado tendrá trazabilidad.
Estado
APROBADA por declaración explícita del responsable del proyecto.

Decisión 033
Fecha
2026-11-28
Nombre
Aclaración del color para hipertensión sistólica aislada.
Descripción
Cuando la presión diastólica es menor de 90 mmHg, una presión sistólica exactamente igual a 140 mmHg se muestra AMARILLA y cualquier presión sistólica mayor de 140 mmHg se muestra ROJA. Como las mediciones se almacenan en enteros de mmHg, el corte inicial configurable para ROJO es 141. Esta regla sustituye el color previo de 140–159 amarillo y 160 o más rojo.
Motivo
Resolver la ambigüedad señalada por el responsable sobre el límite de color de la sistólica aislada.
Impacto
    • El esquema de datos y el contrato de umbrales incluyen el corte específico `sistolica_aislada_roja_desde`, con valor inicial 141, que prevalece sobre el umbral sistólico rojo general cuando la diastólica es <90.
    • La clasificación general por grados del protocolo sigue documentada; la regla anterior de color aislada de la Decisión 014 queda sustituida.
    • DOC-202, DOC-203, DOC-301, DOC-302, DOC-400, DOC-500 y los archivos de seguimiento reflejan el límite aclarado.
Estado
APROBADA por aclaración explícita del responsable médico del proyecto.

Decisión 034
Fecha
2026-11-28
Nombre
Nombre del paciente visible junto con cifras en las vistas médicas universales.
Descripción
Los médicos activos dados de alta pueden buscar y ver el nombre del paciente junto con sus cifras en el listado y detalle del portal médico. Esta autorización no incluye otros datos de la ficha del paciente.
Motivo
Permitir que el médico identifique de forma directa a qué paciente corresponden las cifras y lecturas que puede consultar.
Impacto
    • DOC-302 define búsqueda por nombre y muestra nombre, cifras, lectura reciente y estado.
    • DOC-500 devuelve el nombre en los endpoints de listado/detalle, junto con las cifras autorizadas; no expone otros datos de ficha por esta autorización.
    • El alcance de nombre y cifras queda resuelto para la revisión y aprobación de DOC-302, DOC-400 y DOC-500.
Estado
APROBADA por el responsable del proyecto.

Decisión 035
Fecha
2026-11-28
Nombre
Aprobación de DOC-302, DOC-400 y DOC-500.
Descripción
Tras cerrar la regla de visualización del nombre junto con las cifras (Decisión 034) y alinear los contratos y el modelo de datos, el responsable del proyecto aprobó expresamente el alcance de DOC-302, DOC-400 y DOC-500.
Motivo
Cerrar la revisión documental previa a la implementación funcional.
Impacto
    • Los tres documentos quedan marcados como aprobados.
    • Se marca como completada la línea 10 de `agente/PENDIENTES.md`.
    • Las observaciones futuras de colegas y las revisiones legales/operativas siguen sus pendientes separados y no reabren esta aprobación, salvo que impliquen cambios al alcance aprobado.
Estado
APROBADA por el responsable del proyecto.

Decisión 036
Fecha
2026-12-05
Nombre
Autenticación reforzada de ADMIN para reactivar tokens.
Descripción
Para satisfacer el requisito aprobado de autenticación reforzada reciente al reactivar un token de paciente, ADMIN reingresa su contraseña y el backend emite un JWT de cinco minutos. La ruta de reactivación requiere ese JWT temporal. Este mecanismo se considera suficiente para cumplir el requisito.
Motivo
Precisar el mecanismo operativo de la autenticación reforzada requerida en el flujo administrativo de reactivación de tokens.
Impacto
    • Se aprueba la interpretación implementada en `POST /api/v1/auth/step-up` y `POST /api/v1/admin/solicitudes-token/{solicitud_id}/reactivar`.
    • Se cierra el pendiente de confirmar este mecanismo antes de producción; los demás pendientes de privacidad, conservación y seguridad continúan vigentes por separado.
Estado
APROBADA por confirmación explícita del responsable del proyecto.

Decisión 037
Fecha
2026-12-06
Nombre
Límites de frecuencia para autenticación y ceremonias passkey.
Descripción
Aplicar buckets de tokens persistidos en PostgreSQL, con claves HMAC y respuesta 429 con `Retry-After`. Login y reautenticación ADMIN: capacidad 20 por origen con recarga de un token cada 15 segundos y capacidad 5 por cuenta/origen con recarga cada 180 segundos. Opciones de login passkey: capacidad 10 por origen con recarga cada 30 segundos. Verificación passkey: capacidad 20 por origen con recarga cada 15 segundos y capacidad 5 por credencial/origen con recarga cada 180 segundos. Emisión de activaciones por operador: capacidad 30 con recarga cada 120 segundos; recuperación, capacidad 3 por paciente con recarga cada 8 horas. Opciones de registro: capacidad 10 por origen con recarga cada 30 segundos y capacidad 10 por activación con recarga cada 60 segundos. Finalización de registro: capacidad 10 por origen con recarga cada 30 segundos y capacidad 5 por código de activación con recarga cada 120 segundos. Un desafío WebAuthn se consume al completarse o ante un fallo terminal.
Motivo
Reducir fuerza bruta y abuso automatizado en autenticación y recuperación sin añadir Redis u otra infraestructura al MVP, y conservar límites compartidos entre procesos usando PostgreSQL ya aprobado.
Impacto
    • Los límites se aplican por origen y, cuando corresponde, también por cuenta, credencial, activación, código u operador. Las claves almacenadas son HMAC; no contienen en claro emails, credenciales o códigos de activación.
    • Los fallos no bloquean globalmente la cuenta desde otros orígenes; los tokens se recargan progresivamente. Las respuestas excedidas usan 429 y `Retry-After`.
    • Se agrega `rate_limit_buckets` con una migración Alembic aditiva. La limpieza de buckets inactivos se ejecuta periódicamente.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 040
Fecha
2026-12-06
Nombre
Objetivo de disponibilidad mensual.
Descripción
El objetivo de disponibilidad del servicio será 99.5% mensual. Las opciones de alojamiento consideradas son Vercel + Supabase, Railway y Render; todavía no se selecciona proveedor.
Motivo
Precisar el nivel de disponibilidad esperado para el requisito de acceso 24/7 y registrar las alternativas de alojamiento en evaluación.
Impacto
    • El diseño operativo debe permitir medir la disponibilidad mensual y atender las interrupciones dentro de este objetivo (hasta aproximadamente 3 horas y 36 minutos de indisponibilidad en un mes de 30 días).
    • El objetivo no define todavía ventanas de mantenimiento, exclusiones, responsables de guardia, monitoreo, respaldo, pérdida de datos aceptable ni tiempos de recuperación.
    • “Manual” fue una errata y no añade ningún requisito operativo.
Estado
Objetivo de 99.5% aprobado por instrucción explícita del responsable; proveedor y procedimientos operativos pendientes.

Decisión 038
Fecha
2026-12-06
Nombre
Aceptación electrónica obligatoria del aviso de privacidad.
Descripción
Los alcances legales de PresionWeb fueron validados por un abogado, según informa el responsable del proyecto. Antes de habilitar al paciente para usar la plataforma, deberá aceptar electrónicamente el aviso de privacidad mediante una casilla. El flujo no registrará firmas físicas. El responsable del aviso será el desarrollador, pero queda pendiente definir si aparecerá como persona física o mediante una empresa; aún no se ha elegido proveedor de alojamiento. Los procedimientos de derechos ARCO y los plazos de conservación continúan pendientes.
Motivo
Definir el mecanismo de aceptación del aviso y registrar por separado los datos operativos y aspectos legales todavía no determinados.
Impacto
    • El alta/uso del paciente debe quedar bloqueado hasta registrar la aceptación electrónica.
    • La implementación debe conservar evidencia verificable de la aceptación. El modelo actual cuenta con `consentimiento_expreso` y `consentimiento_fecha`, pero los flujos existentes inicializan la aceptación en falso.
    • La PWA mostrará un descargo visible que indique que PresionWeb no es un canal de emergencias ni sustituye el expediente clínico oficial.
    • La identidad final del responsable y la información del proveedor de alojamiento deben definirse antes de publicar el aviso para producción.
    • El procedimiento ARCO y los plazos de conservación no se consideran resueltos por esta decisión.
Estado
APROBADA por instrucción explícita del responsable del proyecto; alcance legal general informado como validado por abogado. Identidad del responsable, proveedor, ARCO y conservación pendientes.

Decisión 039
Fecha
2026-12-06
Nombre
Correo electrónico opcional para pacientes.
Descripción
El correo electrónico no es un dato obligatorio para las cuentas PACIENTE. El alta del paciente puede realizarse sin correo; las cuentas MEDICO y ADMIN mantienen el correo obligatorio para autenticación.
Motivo
Alinear el modelo de datos y el contrato de alta con el flujo de acceso de pacientes mediante passkey, sin contraseña.
Impacto
    • En `usuarios`, el correo de PACIENTE puede ser NULL; cuando se proporcione, debe ser único.
    • DOC-400 y DOC-500 deben reflejar el correo opcional para PACIENTE y obligatorio para MEDICO/ADMIN.
    • La implementación actual ya declara opcional el correo en el modelo SQLAlchemy y el esquema de alta de paciente; no requiere cambio de esquema de base de datos.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 041
Fecha
2026-12-06
Nombre
Aprobación del roadmap como plan de trabajo.
Descripción
El responsable aprueba `docs/ROADMAP.md` como plan para organizar las fases, prioridades y salidas de trabajo del MVP. Esta aprobación no incorpora requisitos nuevos ni cierra decisiones operativas que el documento mantiene pendientes.
Motivo
Autorizar la ejecución ordenada del trabajo restante según el avance y alcance documentados.
Impacto
    • Las tareas se priorizan conforme al orden y a las fases del roadmap.
    • La selección del proveedor de alojamiento y los objetivos/procedimientos de respaldo y recuperación permanecen pendientes para la fase de despliegue.
    • Los asuntos de privacidad, consentimiento, dependencias y verificación se mantienen según los documentos vigentes.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 042
Fecha
2026-12-06
Nombre
Autorización para añadir y ejecutar pruebas automatizadas.
Descripción
El responsable autoriza añadir y ejecutar las pruebas automatizadas pendientes para verificar permisos, clasificación, inmutabilidad, WebAuthn, tokens y migraciones.
Motivo
Obtener evidencia automatizada de que la implementación respeta los requisitos aprobados.
Impacto
    • Se pueden crear pruebas y ejecutarlas en un entorno aislado, sin alterar datos del proyecto ni de la base local usada para desarrollo.
    • Los resultados, limitaciones de cobertura y fallos encontrados se documentarán en `agente/ESTADO.md` y `agente/PENDIENTES.md`.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 043
Fecha
2026-12-06
Nombre
Separación del trabajo en etapa local y etapa remota.
Descripción
El desarrollo se organizará en dos etapas: primero terminar y verificar el proyecto en la computadora local, usando datos de prueba; después crear y preparar el entorno remoto para acceso por internet.
Motivo
Completar funcionalidad y verificaciones antes de asumir costos, configuración y operación de un hosting remoto.
Impacto
    • La etapa local incluye terminar el aviso y consentimiento, integrar y verificar los clientes con la API y PostgreSQL local, ampliar pruebas y documentar la operación de desarrollo.
    • La etapa remota incluye elegir proveedor, configurar dominio/HTTPS/WebAuthn, aplicar migraciones, definir y probar respaldos/recuperación, monitoreo y disponibilidad.
    • Derechos ARCO, conservación e identidad del responsable del aviso deben resolverse antes del uso real. No se usarán datos reales durante pruebas locales.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 044
Fecha
2026-12-06
Nombre
Identidad y contacto del responsable del tratamiento.
Descripción
El responsable del tratamiento de los datos personales será Rodrigo Romero Martin del Campestre, como persona física. Domicilio: La pajarera #8, Tamazula de Gordiano, Colima. Correo de contacto: rod.rom.ma3@gmail.com.
Motivo
Definir la identidad y el medio de contacto que deberán incluirse en el aviso de privacidad.
Impacto
    • Se cierra la decisión entre persona física o empresa y quedan definidos domicilio y correo de contacto.
    • Incorporar esta información al aviso de privacidad antes de publicarlo.
    • Los derechos ARCO, plazos de conservación y elección de proveedor de alojamiento permanecen pendientes.
Estado
APROBADA por instrucción explícita del responsable del proyecto.

Decisión 045
Fecha
2026-12-09
Nombre
Conservación de datos clínicos durante cinco años tras la baja.
Descripción
Tras la baja de una cuenta de paciente, PresionWeb conservará por cinco años todos los datos clínicos del paciente. El plazo inicia en la fecha efectiva de baja. Al concluirlo, se suprimirán los datos clínicos, salvo que una obligación legal aplicable exija conservarlos por más tiempo; cualquier excepción deberá documentarse y limitarse a los datos y periodo necesarios.
Motivo
Establecer un plazo de conservación de los datos clínicos de PresionWeb posterior a la baja para completar la política de privacidad y orientar el procedimiento de cancelación y supresión.
Impacto
    • El aviso integral y simplificado describirán el periodo de cinco años después de la baja, sujeto a la revisión jurídica final de su aplicación.
    • La baja debe registrar su fecha efectiva y activar el cómputo del plazo; al vencer, se deberá ejecutar la supresión conforme al procedimiento técnico que se defina.
    • Esta decisión aplica a los datos clínicos del paciente. No fija por sí sola el plazo de conservación de los registros de acceso y demás auditorías asociadas al paciente, cuya retención requiere definición explícita.
    • Los cinco años para auditoría del ciclo de tokens y los doce meses para seguridad general siguen rigiéndose por la Decisión 023; esta decisión no altera esos plazos.
Estado
APROBADA por instrucción explícita del responsable del proyecto. La implementación y revisión jurídica de su aplicación siguen pendientes.

Decisión 046
Fecha
2026-12-09
Nombre
Plazos para responder y hacer efectivo un derecho ARCO.
Descripción
Para las solicitudes de derechos ARCO, PresionWeb comunicará la determinación en un plazo máximo de veinte días contados desde el día siguiente a la recepción. Si el ejercicio del derecho resulta procedente, lo hará efectivo en un plazo máximo de quince días contados desde el día siguiente a aquel en que se haya comunicado la respuesta.
Motivo
Alinear los plazos que se informarán a los titulares con el artículo 20 de la LFPDPPP vigente.
Impacto
    • El aviso no describirá estos plazos como días hábiles.
    • Debe definirse e implementarse el procedimiento operativo para recibir, validar, resolver, comunicar y ejecutar solicitudes ARCO; esta decisión de plazos no define el canal ni los requisitos de la solicitud.
    • La redacción y aplicación final se someterán a revisión jurídica junto con el aviso completo.
Estado
APROBADA por instrucción explícita del responsable del proyecto, con referencia al artículo 20 de la LFPDPPP vigente.
