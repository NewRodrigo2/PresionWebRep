from fastapi import APIRouter

from app.api.v1.endpoints import lecturas

api_router = APIRouter()
api_router.include_router(lecturas.router)