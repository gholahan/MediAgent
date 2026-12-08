"""Application settings with caching and validation for MediAgent."""

from functools import lru_cache
from pathlib import Path
from typing import Optional, List
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import Field


# Explicitly load .env with override=True so local .env file takes precedence over stale OS env vars
for parent_dir in [Path(__file__).resolve().parent.parent, Path(__file__).resolve().parent.parent.parent]:
    env_file = parent_dir / ".env"
    if env_file.exists():
        load_dotenv(dotenv_path=env_file, override=True)
        break


class Settings(BaseSettings):
    """Application configuration with environment variable support."""

    # Application
    APP_NAME: str = "MediAgent"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = Field(default=False)
    ENVIRONMENT: str = Field(default="development")

    # API
    API_V1_PREFIX: str = "/api/v1"
    BACKEND_CORS_ORIGINS: str = Field(
        default="http://localhost:3000"
    )

    @property
    def cors_origins(self) -> List[str]:
        """Parse CORS origins from environment variable."""
        if isinstance(self.BACKEND_CORS_ORIGINS, list):
            return self.BACKEND_CORS_ORIGINS

        # Handle comma-separated string
        origins = str(self.BACKEND_CORS_ORIGINS)
        if "," in origins:
            return [o.strip() for o in origins.split(",")]

        # Single origin
        return [origins.strip()] if origins.strip() else ["http://localhost:3000"]

    # Database
    DATABASE_URL: Optional[str] = Field(default=None)
    DATABASE_URL_POOLED: Optional[str] = Field(default=None)

    # Authentication
    SECRET_KEY: str = Field(default="super-secret-key-mediagent-change-in-production-123456")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=30)

    @property
    def async_database_url(self) -> str:
        """Get async database URL safely parsed for asyncpg."""
        url = self.DATABASE_URL or self.DATABASE_URL_POOLED
        if not url:
            return "postgresql+asyncpg://postgres:postgres@localhost:5432/mediagent"

        # Strip query parameters that asyncpg might choke on in connection string
        if "?" in url:
            url = url.split("?", 1)[0]

        if url.startswith("postgres://"):
            url = url.replace("postgres://", "postgresql+asyncpg://", 1)
        elif url.startswith("postgresql://") and "+asyncpg" not in url:
            url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
        elif not url.startswith("postgresql+asyncpg://"):
            if "://" in url:
                _, rest = url.split("://", 1)
                url = f"postgresql+asyncpg://{rest}"
            else:
                url = f"postgresql+asyncpg://{url}"

        return url

    # Storage
    AWS_ENDPOINT_URL_S3: Optional[str] = Field(default=None)
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None)
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None)
    AWS_REGION: Optional[str] = Field(default="us-east-2")
    S3_BUCKET: Optional[str] = Field(default="mediagent")

    # Redis/Celery
    REDIS_URL: Optional[str] = Field(default=None)
    CELERY_BROKER_URL: Optional[str] = Field(default=None)
    CELERY_RESULT_BACKEND: Optional[str] = Field(default=None)

    @property
    def get_celery_broker_url(self) -> str:
        """Get Celery broker URL, ensuring ssl_cert_reqs for rediss://."""
        url = self.CELERY_BROKER_URL or self.REDIS_URL
        if url and url.startswith("rediss://") and "ssl_cert_reqs" not in url:
            separator = "&" if "?" in url else "?"
            url = f"{url}{separator}ssl_cert_reqs=CERT_NONE"
        return url

    @property
    def get_celery_result_backend(self) -> str:
        """Get Celery result backend URL, ensuring ssl_cert_reqs for rediss://."""
        url = self.CELERY_RESULT_BACKEND or self.REDIS_URL
        if url and url.startswith("rediss://") and "ssl_cert_reqs" not in url:
            separator = "&" if "?" in url else "?"
            url = f"{url}{separator}ssl_cert_reqs=CERT_NONE"
        return url

    # Logging
    LOG_LOG_LEVEL: str = Field(default="INFO")
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FILE: Optional[str] = Field(default=None)
    LOG_FORMAT: str = Field(default="%(asctime)s | %(levelname)-5s | %(name)s - %(message)s")
    LOG_JSON: bool = Field(default=False)
    GROQ_API_KEY: Optional[str] = Field(default=None)
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None)
    OPENROUTER_API_KEY: Optional[str] = Field(default=None)
    MEDICAL_OPENROUTER_API_KEY: Optional[str] = Field(default=None)
    DEFAULT_LLM_PROVIDER: str = Field(default="openrouter")
    DEFAULT_OPENROUTER_MODEL: str = Field(default="nvidia/nemotron-3.5-super-vl:free")
    DEFAULT_GROQ_MODEL: str = Field(default="llama-3.3-70b-versatile")

    # Voyage AI
    VOYAGE_API_KEY: Optional[str] = Field(default=None)

    # Tavily
    TAVILY_API_KEY: Optional[str] = Field(default=None)

    # OpenFDA
    OPENFDA_API_KEY: Optional[str] = Field(default=None)

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
