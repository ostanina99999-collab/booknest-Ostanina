"""Проверка работоспособности."""

from fastapi import APIRouter
from pydantic import BaseModel

from app.config import settings

router = APIRouter(tags=["health"])


class Health(BaseModel):
    status: str
    version: str


@router.get("/health", response_model=Health, status_code=200, summary="Проверка работоспособности")
def health() -> Health:
    """Возвращает `ok`, если приложение запущено. Нужен для мониторинга и деплоя."""
    return Health(status="ok", version=settings.version)
