# PresionWebRep

PresionWebRep
Sistema para el registro de presión arterial por parte del paciente y visualización de la información por parte del médico mediante una plataforma web.

Objetivo
Permitir que los pacientes registren sus mediciones de presión arterial y que los médicos consulten la evolución de múltiples pacientes.

## Estado

Implementación parcial. La dirección de producto y los contratos aprobados están en `docs/`; el estado operativo está en `agente/ESTADO.md`.

## Frontend

Las dos apps React/TypeScript y el paquete API compartido viven en el workspace npm `frontend/`. Se requiere Node.js 22.22 o posterior.

Desde `frontend/`, instala dependencias y ejecuta una app:

```powershell
npm install
npm run dev:pwa
```

Para iniciar el shell del portal médico, usa `npm run dev:portal`. La salida de producción se crea con `npm run build`; el hosting estático debe dirigir las rutas de la SPA a `index.html`.

La PWA permite capturar lecturas únicamente con conexión. El service worker precarga recursos de interfaz y no almacena respuestas de la API ni datos del paciente. Configura `VITE_API_BASE_URL` según el backend; cada app incluye un `.env.example`.

La documentación se encuentra en `docs/`.
