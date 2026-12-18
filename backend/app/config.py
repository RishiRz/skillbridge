from functools import lru_cache
from typing import List
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEV_DEFAULT_JWT_SECRET = "dev-only-insecure-secret-change-in-production-32bytes"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    APP_NAME: str = "SkillBridge API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    ENABLE_DOCS: bool = True

    MONGODB_URI: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "skillbridge"

    JWT_SECRET_KEY: str = DEV_DEFAULT_JWT_SECRET
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    CORS_ORIGINS: str = "http://localhost:3000"
    CORS_ORIGIN_REGEX: str = r"^https://skillbridge(-[a-z0-9-]+)?\.vercel\.app$"

    ENABLE_SPACY: bool = True
    SPACY_MODEL: str = "en_core_web_sm"
    ENABLE_SENTENCE_TRANSFORMERS: bool = False
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    MAX_UPLOAD_SIZE_MB: int = 5
    AUTH_RATE_LIMIT_PER_MINUTE: int = 20

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        if self.ENVIRONMENT.lower() == "production":
            if self.JWT_SECRET_KEY == DEV_DEFAULT_JWT_SECRET or len(self.JWT_SECRET_KEY) < 32:
                raise ValueError(
                    "Production requires a strong JWT_SECRET_KEY (minimum 32 characters, not default)."
                )
            if "localhost" in self.MONGODB_URI and "127.0.0.1" not in self.MONGODB_URI:
                # Allow explicit local override only if intentional, but ensure URI is non-empty
                if not self.MONGODB_URI.strip():
                    raise ValueError("MONGODB_URI must be configured in production.")
        return self

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    @property
    def cors_origin_list(self) -> List[str]:
        return [
            origin.strip().strip('"').strip("'").rstrip("/")
            for origin in self.CORS_ORIGINS.split(",")
            if origin.strip()
        ]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
