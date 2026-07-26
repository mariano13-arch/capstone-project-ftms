from __future__ import annotations

from functools import lru_cache

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore", case_sensitive=False)

    db_host: str = Field(default="localhost", validation_alias="FTMS_DB_HOST")
    db_port: int = Field(default=5432, validation_alias="FTMS_DB_PORT")
    db_name: str = Field(default="ftms", validation_alias="POSTGRES_DB")
    db_user: str = Field(default="ftms_app", validation_alias="FTMS_DB_USER")
    db_password: str = Field(
        default="dev-only-app-password",
        validation_alias="FTMS_DB_PASSWORD",
    )
    cors_origins: str = Field(
        default="http://localhost:5173",
        validation_alias="FTMS_CORS_ORIGINS",
    )
    max_telemetry_bytes: int = Field(
        default=4096,
        ge=1024,
        le=65536,
        validation_alias="FTMS_MAX_TELEMETRY_BYTES",
    )
    stale_after_seconds: int = Field(
        default=60,
        ge=1,
        le=3600,
        validation_alias="FTMS_STALE_AFTER_SECONDS",
    )
    session_cookie_name: str = Field(
        default="ftms_session",
        validation_alias="FTMS_SESSION_COOKIE_NAME",
    )
    session_cookie_secure: bool = Field(
        default=False,
        validation_alias="FTMS_SESSION_COOKIE_SECURE",
    )
    session_ttl_hours: int = Field(
        default=12,
        ge=1,
        le=168,
        validation_alias="FTMS_SESSION_TTL_HOURS",
    )

    @field_validator(
        "db_host",
        "db_name",
        "db_user",
        "db_password",
        "session_cookie_name",
    )
    @classmethod
    def must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("must not be blank")
        return value

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )

    @property
    def allowed_cors_origins(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
