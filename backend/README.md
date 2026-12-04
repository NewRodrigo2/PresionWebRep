# Backend PresionWeb

## Migraciones

Desde esta carpeta, aplica el esquema inicial a una base PostgreSQL vacía con:

```powershell
alembic upgrade head
```

La migración inicial se detiene si encuentra tablas de aplicación sin historial Alembic. No migra ni elimina esas tablas; primero se debe revisar y respaldar esa base.

## Primer administrador

Después de aplicar el esquema, define temporalmente `BOOTSTRAP_ADMIN_NAME`, `BOOTSTRAP_ADMIN_LAST_NAME`, `BOOTSTRAP_ADMIN_EMAIL` y `BOOTSTRAP_ADMIN_PASSWORD` en el entorno y ejecuta:

```powershell
python -m app.scripts.bootstrap_admin
```

El comando crea una sola cuenta ADMIN y se niega a cambiar cuentas si ya existe una. No imprime ni guarda la contraseña en archivos del proyecto.

Para el navegador local, sirve `frontend/pwa-paciente/` en `http://localhost:5500`; configura `WEBAUTHN_RP_ID` y `WEBAUTHN_ORIGIN` según el dominio final. WebAuthn requiere HTTPS fuera de localhost.
