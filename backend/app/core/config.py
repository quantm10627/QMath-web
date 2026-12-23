from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_ENV: str = "development"
    APP_NAME: str = "QMath API"
    API_V1_PREFIX: str = "/api/v1"

    # Dual-DB: SQLite by default for zero-setup local dev; switch to Neon PostgreSQL via .env
    DATABASE_URL: str = "sqlite+aiosqlite:///./qmath_local.db"

    JWT_SECRET_KEY: str = "dev-qmath-super-secret-change-in-production-min-32-chars"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    AI_DAILY_LIMIT_DEFAULT: int = 30

    CLOUDINARY_URL: str = ""
    BREVO_API_KEY: str = ""
    SENTRY_DSN: str = ""
    RATE_LIMITER_BACKEND: str = "database"
    STORAGE_BACKEND: str = "local"

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")


@lru_cache
def get_settings() -> Settings:
    return Settings()
