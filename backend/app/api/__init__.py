from fastapi import APIRouter

from app.api import agents, health, memory, metrics, rag, settings

api_router = APIRouter(prefix="/api")
api_router.include_router(agents.router)
api_router.include_router(memory.router)
api_router.include_router(rag.router)
api_router.include_router(metrics.router)
api_router.include_router(settings.router)
api_router.include_router(health.router)
