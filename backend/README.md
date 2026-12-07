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

## Frontend

El workspace de npm se encuentra en `frontend/` y contiene la PWA de pacientes, el portal médico y el cliente API compartido. Copia `frontend/pwa-paciente/.env.example` a `.env` dentro de esa app si necesitas cambiar la URL del backend.

Desde `frontend/`, instala dependencias con `npm install` y ejecuta la PWA con `npm run dev:pwa`. El servidor local de Vite usa un origen válido para WebAuthn en desarrollo; configura `WEBAUTHN_RP_ID` y `WEBAUTHN_ORIGIN` según el dominio final. WebAuthn requiere HTTPS fuera de localhost.
