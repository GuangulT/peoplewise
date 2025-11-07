# src/core/config.py
from __future__ import annotations

from typing import Optional, List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # -------- App / API --------
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "PeopleWise API"

    DATABASE_URL: Optional[str] = None            # postgresql+asyncpg://user:pass@host:port/db
    AI_DATABASE_URL: Optional[str] = None         # postgresql+asyncpg://ai_user:pass@host:port/db
    AI_SERVICE_API_KEY: Optional[str] = None      # header x-api-key for service access
    AI_SERVICE_USER_ID: str = "ai_service"        # pseudo user id used when x-api-key auth

    # -------- Auth (JWT) --------
    SECRET_KEY: str = "a_very_secret_key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # -------- CORS --------
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]

    # -------- Front-end (optional mirror) --------
    VITE_MOCK: Optional[bool] = False
    VITE_API_URL: Optional[str] = "http://localhost:8000"

    # -------- Optional services --------
    S3_BUCKET_NAME: Optional[str] = None
    S3_ACCESS_KEY_ID: Optional[str] = None
    S3_SECRET_ACCESS_KEY: Optional[str] = None
    S3_REGION: Optional[str] = None
    S3_ENDPOINT_URL: Optional[str] = None

    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None

    # -------- AI (OpenAI) --------
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4o-mini"
    OPENAI_MAX_OUTPUT_TOKENS: int = 800

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )


settings = Settings()
