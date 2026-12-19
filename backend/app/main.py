"""Точка входа: только сборка приложения, вся логика лежит в пакетах рядом."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.core.handlers import register_handlers
from app.core.middleware import RequestLoggingMiddleware, configure_logging
from app.routers import auth, authors, books, health, loans

TAGS = [
    {"name": "auth", "description": "Регистрация, вход и токены"},
    {"name": "books", "description": "Книги каталога"},
    {"name": "authors", "description": "Авторы и их книги"},
    {"name": "loans", "description": "Выдачи книг"},
    {"name": "health", "description": "Служебные эндпоинты"},
]

configure_logging(settings.log_level)

app = FastAPI(title=settings.title, version=settings.version, description=settings.description, openapi_tags=TAGS)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,  # явный список, никогда не "*"
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
    expose_headers=["X-Request-ID"],
)
register_handlers(app)
app.include_router(health.router)
for module in (auth, authors, books, loans):
    app.include_router(module.router, prefix=settings.api_prefix)
