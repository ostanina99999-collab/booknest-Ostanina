"""Точка входа: только сборка приложения, вся логика лежит в пакетах рядом."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.core.deps import get_author_repo, get_book_repo
from app.core.middleware import RequestLoggingMiddleware, configure_logging
from app.repositories.seed import seed_demo_data
from app.routers import authors, books, health

TAGS = [
    {"name": "books", "description": "Книги каталога"},
    {"name": "authors", "description": "Авторы и их книги"},
    {"name": "health", "description": "Служебные эндпоинты"},
]


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    configure_logging()
    if settings.seed_demo_data:
        seed_demo_data(get_author_repo(), get_book_repo())
    yield


app = FastAPI(
    title=settings.title,
    version=settings.version,
    description=settings.description,
    openapi_tags=TAGS,
    lifespan=lifespan,
)
app.add_middleware(RequestLoggingMiddleware)
app.include_router(health.router)
app.include_router(authors.router, prefix=settings.api_prefix)
app.include_router(books.router, prefix=settings.api_prefix)
