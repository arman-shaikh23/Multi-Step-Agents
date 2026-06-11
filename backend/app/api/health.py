"""Health check endpoint."""

from fastapi import APIRouter

from app import __version__
from app.config import get_settings
from app.rag.chroma_store import get_chroma_store

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    settings = get_settings()
    chroma_status = "ok"
    try:
        get_chroma_store().get_chunk_count()
    except Exception:
        chroma_status = "error"

    return {
        "status": "healthy",
        "version": __version__,
        "model": settings.default_model,
        "database": "ok",
        "chroma": chroma_status,
    }
