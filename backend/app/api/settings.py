"""Settings API routes."""

from fastapi import APIRouter

from app.config import get_settings
from app.models.schemas import SettingsUpdate

router = APIRouter(prefix="/settings", tags=["settings"])

_runtime_settings = {}


@router.get("")
async def get_app_settings():
    settings = get_settings()
    return {
        "default_model": settings.default_model,
        "embedding_model": settings.embedding_model,
        "short_term_memory_limit": settings.short_term_memory_limit,
        "agent_max_iterations": settings.agent_max_iterations,
        "rate_limit_per_minute": settings.rate_limit_per_minute,
        "max_upload_size_mb": settings.max_upload_size_mb,
        "nvidia_nim_base_url": settings.nvidia_nim_base_url,
        **_runtime_settings,
    }


@router.patch("")
async def update_settings(update: SettingsUpdate):
    settings = get_settings()
    if update.default_model:
        settings.default_model = update.default_model
        _runtime_settings["default_model"] = update.default_model
    if update.short_term_memory_limit:
        settings.short_term_memory_limit = update.short_term_memory_limit
        _runtime_settings["short_term_memory_limit"] = update.short_term_memory_limit
    if update.use_memory is not None:
        _runtime_settings["use_memory"] = update.use_memory
    if update.use_rag is not None:
        _runtime_settings["use_rag"] = update.use_rag
    return await get_app_settings()
