"""Application configuration and environment validation."""

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOADS_DIR = BASE_DIR / "uploads"
LOGS_DIR = BASE_DIR / "logs"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR.parent / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    nvidia_nim_api_key: str = Field(..., alias="NVIDIA_NIM_API_KEY")
    nvidia_nim_base_url: str = Field(
        default="https://integrate.api.nvidia.com/v1",
        alias="NVIDIA_NIM_BASE_URL",
    )
    default_model: str = Field(
        default="meta/llama-3.1-8b-instruct",
        alias="DEFAULT_MODEL",
    )
    tavily_api_key: str = Field(default="", alias="TAVILY_API_KEY")
    app_env: str = Field(default="development", alias="APP_ENV")
    debug: bool = Field(default=False, alias="DEBUG")
    cors_origins: str = Field(
        default="http://localhost:5173,http://127.0.0.1:5173",
        alias="CORS_ORIGINS",
    )
    rate_limit_per_minute: int = Field(default=30, alias="RATE_LIMIT_PER_MINUTE")
    database_url: str = Field(
        default=f"sqlite+aiosqlite:///{DATA_DIR / 'agent_framework_lab.db'}",
        alias="DATABASE_URL",
    )
    chroma_persist_dir: str = Field(default=str(DATA_DIR / "chroma"), alias="CHROMA_PERSIST_DIR")
    embedding_model: str = Field(default="BAAI/bge-small-en-v1.5", alias="EMBEDDING_MODEL")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    short_term_memory_limit: int = 20
    max_upload_size_mb: int = 10
    agent_max_iterations: int = 8

    @field_validator("nvidia_nim_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        if not v or v == "your_nvidia_nim_api_key_here":
            raise ValueError(
                "NVIDIA_NIM_API_KEY must be set in .env file"
            )
        return v

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    for directory in (DATA_DIR, UPLOADS_DIR, LOGS_DIR):
        directory.mkdir(parents=True, exist_ok=True)
    return Settings()
