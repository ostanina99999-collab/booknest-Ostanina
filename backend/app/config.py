"""Настройки приложения. Значения по умолчанию можно переопределить переменными окружения."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    title: str = "BookNest API"
    version: str = "1.0.0"
    description: str = (
        "REST API книжного клуба BookNest: книги и авторы.\n\n"
        "Данные хранятся в памяти процесса и пропадают при перезапуске (база данных появится в ЛР 8)."
    )
    api_prefix: str = "/api/v1"
    seed_demo_data: bool = True


def load_settings() -> Settings:
    return Settings(seed_demo_data=os.getenv("BOOKNEST_SEED", "1") == "1")


settings = load_settings()
