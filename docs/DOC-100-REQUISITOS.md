# DOC-100 - PRODUCT EQUIREMENTS DOCUMENT

Visión:Facilitar el seguimiento remoto de pacientes hipertensos.

Objetivos Paciente:
- Registrar presión.
- Ver historial.
- Ver gráficas.
- Uso sencillo.
Objetivos Médico:
- Ver todos los pacientes.
- Revisar tendencias.
- Detectar riesgos.
- Acceso web.
Requisitos funcionales:
Paciente:
- Acceso del paciente sin contraseña mediante passkey WebAuthn; activación y recuperación asistidas en consulta, independientes del token de selección del médico principal.
- Registrar lectura.
- Ver historial.
- Ver gráficas.
- Las lecturas registradas son inmutables: no se editan ni eliminan; ante un error, el paciente registra una nueva lectura.
Médico:
- Login.
- Ver pacientes.
- Ver detalle.
- Ver gráficas.
- Configurar alertas.
- Consultar lecturas sin editarlas ni eliminarlas.
Administrador:
- Crear médicos.
- Crear pacientes.
- Asignar pacientes.
- No puede editar ni eliminar lecturas.
- La creación de paciente no requiere contraseña.
Requisitos no funcionales:
- Fácil uso.
- Móvil.
- Responsive.
- Seguro.
- Disponible 24/7.
Principios:
- Menos clics.
- Pantallas limpias.
- Datos claros.
- Diseño para adultos mayores.
