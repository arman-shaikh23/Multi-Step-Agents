"""Agent Framework Lab - FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app import __version__
from app.api import api_router
from app.config import get_settings
from app.logging_config import get_logger, setup_logging
from app.memory.database import init_db
from app.rate_limit import limiter

setup_logging()
logger = get_logger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Agent Framework Lab v%s", __version__)
    await init_db()
    yield
    logger.info("Shutting down Agent Framework Lab")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Agent Framework Lab",
        description="Compare LangChain, LlamaIndex, and Pure SDK AI agents",
        version=__version__,
        lifespan=lifespan,
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        logger.info("Request: %s %s", request.method, request.url.path)
        try:
            response = await call_next(request)
            logger.info("Response: %s %d", request.url.path, response.status_code)
            return response
        except Exception as exc:
            logger.error("Request failed: %s", exc, exc_info=True)
            return JSONResponse(status_code=500, content={"detail": str(exc)})

    app.include_router(api_router)

    return app


app = create_app()
