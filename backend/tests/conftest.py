"""Pytest configuration and fixtures."""

import os
import sys
from pathlib import Path

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

os.environ.setdefault("NVIDIA_NIM_API_KEY", "test-api-key-for-pytest")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("CHROMA_PERSIST_DIR", str(Path(__file__).parent / "test_chroma"))
os.environ.setdefault("APP_ENV", "test")

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings
from app.main import create_app
from app.memory.database import init_db

get_settings.cache_clear()


@pytest_asyncio.fixture
async def app():
    application = create_app()
    await init_db()
    yield application


@pytest_asyncio.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
