from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional
import os
import secrets


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CityPulse AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Security — set SECRET_KEY in environment for production
    SECRET_KEY: str = Field(default_factory=lambda: secrets.token_urlsafe(32))
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database - SQLite for local dev, PostgreSQL (postgresql+asyncpg://) for production
    DATABASE_URL: str = "sqlite+aiosqlite:////tmp/citypulse.db" if os.getenv("VERCEL") else "sqlite+aiosqlite:///./citypulse.db"

    # AI Provider — "auto" uses Gemini if GEMINI_API_KEY is set, else Ollama/mock
    GEMINI_API_KEY: Optional[str] = None
    AI_PROVIDER: str = "auto"  # "auto" | "ollama" | "gemini" | "mock"

    # Ollama local AI configuration
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_TEXT_MODEL: str = "llama3.1:latest"
    OLLAMA_VISION_MODEL: str = "llava:13b"

    # File Upload
    UPLOAD_DIR: str = "/tmp/uploads" if os.getenv("VERCEL") else "uploads"
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/png", "image/webp", "image/gif"]

    # CORS
    FRONTEND_URL: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
