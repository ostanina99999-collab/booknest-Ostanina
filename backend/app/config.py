"""Настройки приложения: всё, что зависит от машины или секретно, приходит из окружения."""

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    title: str = "BookNest API"
    version: str = "2.1.0"
    description: str = "REST API книжного клуба BookNest: книги, авторы, пользователи и выдачи."
    api_prefix: str = "/api/v1"

    # Без значений по умолчанию: приложение не запустится, пока их не задали явно
    database_url: str
    secret_key: str = Field(min_length=32)

    access_ttl_min: int = Field(default=15, ge=1, le=30)
    refresh_ttl_days: int = Field(default=7, ge=1, le=7)
    cors_origins: list[str] = []
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


settings = Settings()
