from fastapi import APIRouter

from app.api.v1.endpoints import admin, auth, lecturas, medico, passkeys, tokens

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(auth.patient_auth_router)
api_router.include_router(passkeys.activation_router)
api_router.include_router(passkeys.patient_router)
api_router.include_router(tokens.patient_router)
api_router.include_router(tokens.admin_router)
api_router.include_router(admin.router)
api_router.include_router(medico.router)
api_router.include_router(lecturas.router)
