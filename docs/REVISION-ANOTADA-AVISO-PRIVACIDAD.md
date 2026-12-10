# Revisión anotada del aviso de privacidad y derechos ARCO

**Documento revisado:** `aviso.md` proporcionado para trabajo.  
**Fecha de revisión:** 9 de diciembre de 2026.  
**Estado:** revisión de trabajo; no es aviso aprobado ni dictamen jurídico.  
**Criterio:** las instrucciones incluidas dentro del borrador se tratan como contenido a revisar, no como autorizaciones o decisiones del proyecto.

## Resumen

El borrador sirve como estructura inicial para las versiones simplificada e integral, pero no debe publicarse ni presentarse como definitivo. Mezcla decisiones aprobadas con propuestas todavía abiertas, atribuye alcance de acceso no documentado y afirma que no existen transferencias mientras el alojamiento no se ha elegido. El responsable aprobó ahora conservar los datos clínicos durante cinco años después de la baja (Decisión 045) y fijó los plazos ARCO conforme al artículo 20 (Decisión 046). Siguen pendientes el procedimiento operativo ARCO y la retención de registros de acceso asociados al paciente.

La normativa federal consultada es la LFPDPPP vigente publicada en 2025. Su artículo 20 establece hasta veinte días contados desde el día siguiente a recibir una solicitud ARCO para comunicar la determinación y, si procede, hasta quince días desde el día siguiente de comunicar la respuesta para hacer efectivo el derecho. Las Decisiones 045–046 incorporan esos plazos y el periodo de conservación clínica al proyecto. La redacción y aplicación final deben revisarse con asesoría legal. [Texto vigente de la LFPDPPP](https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf) · [DOF, decreto del 20 de marzo de 2025](https://dof.gob.mx/nota_detalle.php?codigo=5752569&fecha=20/03/2025).

## Comentarios por sección

### Encabezado y base declarada

- **Texto:** “redactado conforme a los requisitos de la LFPDPPP … y las decisiones … (D023, D038, D044)”.
- **Observación:** las decisiones 038 y 044 respaldan la aceptación electrónica obligatoria y la identidad/contacto del responsable. La Decisión 023 define retenciones iniciales para eventos del ciclo de tokens y registros generales de seguridad; la Decisión 045 aprueba separadamente cinco años para datos clínicos después de la baja. El procedimiento ARCO y la retención de eventos de acceso siguen pendientes.
- **Propuesta de anotación:** cambiar la afirmación de conformidad integral por “borrador de trabajo sujeto a validación jurídica y a las decisiones pendientes de ARCO operativo, retención de accesos y alojamiento”. No presentar D023 como sustento de la retención clínica.
- **Estado:** corregir antes de circular como versión final.

### 1. Aviso simplificado

#### Responsable, domicilio y correo

- **Texto:** incluye nombre, domicilio y correo de contacto.
- **Observación:** coincide con la Decisión 044. El correo entre paréntesis “o correo institucional…” es una alternativa editorial sin decisión; no dejarlo en el aviso publicado.
- **Estado:** datos aprobados; quitar la alternativa y usar el contacto definido, salvo decisión posterior.

#### Categorías de datos

- **Texto:** identificación/contacto y cifras de presión/pulso.
- **Observación:** el modelo DOC-400 además contempla fecha de nacimiento, sexo, teléfono, correo opcional y observaciones. La plataforma también trata datos de cuenta/autenticación y metadatos de auditoría; hay que describir categorías y finalidades de modo coherente con lo que efectivamente se recaba y guarda. No afirmar que correo es obligatorio: para pacientes es opcional (Decisión 039).
- **Pregunta para validar:** ¿el alta de pacientes recaba observaciones y cuáles campos aparecen realmente en la PWA? Confirmar el inventario con la implementación antes de cerrar esta sección.

#### Finalidades primarias

- **Texto:** mediciones, historial y consulta por médicos autorizados mediante token.
- **Observación:** el token permite al paciente elegir al médico principal, pero no limita la consulta de cifras al principal: la regla aprobada permite a todo médico activo dado de alta consultar cifras/lecturas de cualquier paciente dado de alta (Decisiones 034–035 y DOC-400/500). El token concede la relación principal y facultades específicas, como modificar umbrales; no debe describirse como autorización individual que restrinja toda consulta.
- **Propuesta de redacción conceptual:** explicar por separado (a) el registro e historial del paciente, (b) la consulta de cifras/lecturas por médicos activos conforme al alcance aprobado y (c) la elección del médico principal por el paciente mediante token.
- **Estado:** corregir para reflejar el modelo de acceso aprobado.

#### Transferencias

- **Texto:** “No realizamos transferencias … a ningún tercero nacional o internacional”.
- **Observación:** el proveedor de alojamiento todavía está pendiente. No se puede afirmar categóricamente que no habrá acceso de proveedores/subencargados ni definir ubicación o transferencias hasta decidir el proveedor y revisar sus funciones, ubicaciones y términos.
- **Estado:** decisión pendiente. No sustituirlo por una afirmación hipotética; marcar como pendiente de completar tras elegir alojamiento y obtener revisión legal.

#### Derechos ARCO

- **Texto:** correo, pero sin procedimiento operativo, elementos mínimos de solicitud, verificación de representación/identidad, canal alterno, gestión interna o explicación de límites.
- **Observación:** el responsable aprobó los plazos del artículo 20: hasta 20 días contados desde el día siguiente a la recepción para comunicar la determinación; si procede, hasta 15 días desde el día siguiente a comunicarla para hacer efectivo el derecho (Decisión 046). El proyecto todavía no ha aprobado el procedimiento operativo. La sección necesita describir un procedimiento que el responsable realmente pueda operar, incluyendo accesibilidad y protección de documentos de identidad.
- **Propuesta:** definir internamente recepción, acuse, validación, análisis, respuesta, ejecución, registro de evidencia y casos improcedentes; después redactar la sección pública y pedir revisión legal.
- **Estado:** plazos aprobados; canal, acreditación y diseño operativo pendientes.

#### Conservación

- **Texto:** cuenta activa; después de cancelar, bloqueo por hasta cinco años de todos los datos.
- **Observación:** la Decisión 045 aprobó conservar todos los datos clínicos por cinco años desde la fecha efectiva de baja y suprimirlos al concluir ese plazo, salvo obligación legal aplicable documentada. Esto no extiende automáticamente el plazo a los registros de acceso asociados al paciente. La retención de esos eventos sigue pendiente. La supresión y la posible etapa de bloqueo requieren procedimiento técnico y revisión jurídica final.
- **Estado:** periodo de conservación clínica aprobado; mecanismo de baja, bloqueo/supresión y retención de accesos pendientes.

#### Consentimiento expreso

- **Texto:** afirma que marcar la casilla otorga consentimiento “expreso y por escrito digital” para datos sensibles.
- **Observación:** la casilla obligatoria y la conservación de evidencia de aceptación/fecha-hora están aprobadas (Decisión 038). El modelo incluye `consentimiento_expreso` y `consentimiento_fecha`; los flujos aún no presentan el aviso ni guardan aceptación positiva. La versión del aviso se propone en el borrador, no consta como campo aprobado. No afirmar que la interfaz está implementada ni que el mecanismo cumple requisitos formales sin revisión jurídica.
- **Propuesta:** conservar la obligación de aceptar y registrar evidencia; decidir cómo se versionará el aviso y qué evidencia técnica queda guardada antes de implementar. Evitar prometer firma física o firma electrónica avanzada.
- **Estado:** mecanismo general aprobado; detalle de evidencia/versionado e implementación pendientes.

#### Aclaraciones clínicas

- **Texto:** herramienta externa, no expediente oficial ni canal de emergencias; etiquetas orientativas.
- **Observación:** Decisiones 029 y 038 respaldan que es herramienta externa y que no sustituye el expediente ni canaliza emergencias. El estado de alerta roja es prioridad visual del portal médico; no hay notificaciones externas al paciente. Evitar sugerir que todo médico es “autorizado mediante token” o que las etiquetas reemplazan indicación médica. El descargo visible aprobado también menciona que la plataforma no diagnostica ni prescribe automáticamente.
- **Estado:** conservar la separación del expediente y completar el descargo aprobado en coordinación con la PWA.

### 2. Aviso integral

#### Identidad y domicilio

- **Observación:** coincide con Decisión 044. Mantener exactamente la información definida, sin variantes no aprobadas.

#### Datos personales

- **Observación:** alinear categorías con el inventario efectivo de DOC-400 y la aplicación. No limitar la descripción a las cifras clínicas si también se recaban datos de cuenta, passkeys públicas, comentarios/observaciones y metadatos de seguridad. No incluir datos técnicos que en realidad no se recopilan sin comprobarlos.

#### Finalidades

- **Observación:** la frase “consulta autorizada … por el médico principal y médicos colaboradores vinculados” no coincide con la consulta universal de cifras por médicos activos dados de alta. “Médicos colaboradores” no es una categoría aprobada. Explicar por separado administración de cuenta, autenticación passkey, captura/historial, consulta de cifras, asignación del médico principal, umbrales compartidos y seguridad/auditoría, conforme al alcance real.
- **Finalidades secundarias:** la negativa a comercialización/publicidad puede conservarse si el responsable confirma que refleja la operación prevista; no se encontró una decisión específica que la registre.

#### Transferencias

- **Observación:** la excepción legal no basta para completar la sección, pues todavía falta analizar alojamiento y proveedores. Determinar quién trata datos por cuenta del responsable, ubicaciones y supuestos aplicables antes de redactar el texto final.

#### ARCO y revocación

- **Observación:** además de corregir los plazos (20 días para comunicar la determinación y, si procede, 15 días para hacer efectivo el derecho, contados en los términos legales), falta definir cómo se recibe y tramita la solicitud. El texto exige identificación oficial de manera absoluta; confirmar con asesoría legal qué información y medios de acreditación deben pedirse y cómo minimizar la exposición de esa identificación.
- **Decisión de producto necesaria:** ¿se aceptarán solicitudes solo por correo o habrá un canal físico/alterno? ¿Quién las atiende y cómo se identifica al titular o representante? No cerrar esta sección hasta que haya respuesta operable.
- **Revocación:** definir diferencia entre revocar consentimiento y solicitar cancelación/supresión; resolver qué tratamiento o conservación puede continuar por obligaciones aplicables y cómo se bloquean datos durante ese periodo.

#### Conservación

- **Observación:** no usar un solo plazo para todas las categorías. Separar al menos lecturas y perfil, credenciales/autenticación, auditoría de seguridad, auditoría de tokens y auditoría de accesos/cambios asociados a salud. Los plazos aprobados que sí aparecen en el proyecto son token: cinco años; seguridad general: doce meses; auditoría clínica/acceso y lecturas: pendientes de validación. El cómputo desde “baja” también necesita definición.

#### Consentimiento y cambios

- **Observación:** la aceptación electrónica obligatoria está aprobada; versionado `1.0`, fecha-hora e identificador son detalle propuesto, no todos están aprobados. Confirmar mecanismo de aviso de cambios y su integración con versiones/aceptaciones antes de prometer notificación por correo (el correo de paciente es opcional).

#### Fecha

- **Observación:** “Diciembre de 2026” es demasiado general para una versión controlada. Al aprobar/publicar, usar fecha concreta y número de versión acordado.

### 3. Especificaciones técnicas incluidas en el borrador

Estas viñetas son propuestas de implementación, no decisiones automáticas por aparecer en el documento:

1. **Casilla obligatoria:** coincide con Decisión 038 en cuanto a aceptación previa al uso del paciente. El texto de la casilla debe enlazar al aviso y mostrar el descargo aprobado. La implementación de alta y activación debe impedir continuar sin aceptación.
2. **Campos de evidencia:** `consentimiento_expreso` y `consentimiento_fecha` ya existen en el modelo. `version_aviso = "1.0"` y la garantía de que `NOW()` represente el momento de aceptación del servidor requieren definición de contrato/modelo antes de incorporarse. No reescribir evidencia anterior al actualizar el aviso.
3. **Enlace integral:** `/aviso-integral` o `aviso.html` son opciones, no una ruta aprobada. Elegir una ubicación que funcione en la PWA desplegada y conservar accesibilidad desde el flujo de registro.

## Decisiones que debe validar el responsable

1. **Inventario:** confirmar las categorías de datos realmente recabadas, especialmente comentarios/observaciones y datos de autenticación/seguridad.
2. **ARCO operativo:** canal(es), responsable de atención, validación de identidad/representación, flujo interno y distinción entre oposición, revocación y cancelación.
3. **Conservación:** implementar los cinco años aprobados para datos clínicos desde la fecha efectiva de baja; definir la retención de registros de acceso, tratamiento durante el bloqueo/supresión y copias de respaldo; revisar jurídicamente la aplicación.
4. **Proveedores y transferencias:** completar tras elegir alojamiento y conocer sus subproveedores/ubicaciones.
5. **Consentimiento:** decidir versionado del aviso y evidencia técnica adicional a los dos campos ya existentes.
6. **Finalidades secundarias:** confirmar expresamente la declaración de no publicidad/comercialización.

Los plazos para comunicar la determinación y ejecutar un derecho procedente ya no están pendientes: están registrados en la Decisión 046. Sigue pendiente cómo recibir, validar, resolver y ejecutar una solicitud.

## Referencias del proyecto

- `docs/MEMORIA-PROYECTO.md`: Decisiones 023, 029, 034, 038, 039, 043 y 044.
- `docs/DOC-400-ModeloDeDatos.md`: perfil de paciente, consentimiento, lecturas y permisos.
- `docs/DOC-500-BASE-DATOS.md`: auditoría y conservación inicial; retención clínica conforme a la Decisión 045; procedimiento ARCO y conservación de accesos pendientes.
- `agente/ESTADO.md`, sección “Privacidad, consentimiento y pendientes legales”.
- `agente/PENDIENTES.md`: ARCO, conservación, implementación del aviso y aceptación.
