from fastapi import APIRouter

from app.api.v1.programas.endpoints import router as programas_router
from app.api.v1.asignaturas.endpoints import router as asignaturas_router
from app.api.v1.prerequisitos.endpoints import router as prerequisitos_router
from app.api.v1.malla.endpoints import router as malla_router
from app.api.v1.interno.endpoints import router as interno_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(programas_router)
api_router.include_router(asignaturas_router)
api_router.include_router(prerequisitos_router)
api_router.include_router(malla_router)
api_router.include_router(interno_router)