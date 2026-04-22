"""
Agregador central de rotas de todos os módulos.
"""

from fastapi import APIRouter
from app.modules.estados.presentation.routes import router as estados_router
from app.modules.municipios.presentation.routes import router as municipios_router

api_router = APIRouter()
api_router.include_router(estados_router)
api_router.include_router(municipios_router)
