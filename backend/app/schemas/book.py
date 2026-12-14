"""Схемы книги: Create (вход), Update (частичное обновление), Read (выход)."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.validators import (
    CURRENT_YEAR,
    ensure_has_letters_or_digits,
    normalize_isbn,
)

Genre = Literal["novel", "romance", "fantasy", "detective", "scifi"]
BookSort = Literal["title", "-title", "year", "-year"]

# Поля, которые нельзя явно обнулить через PATCH (description можно)
_NOT_NULLABLE = ("title", "isbn", "author_id", "genre", "year", "available")


class BookCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Dune",
                    "isbn": "978-0-441-01359-3",
                    "author_id": 1,
                    "genre": "scifi",
                    "year": 1965,
                    "description": "Роман о пустынной планете Арракис.",
                    "available": True,
                }
            ]
        },
    )

    title: str = Field(min_length=1, max_length=200, description="Название")
    isbn: str = Field(description="ISBN-13, дефисы допускаются; хранится без дефисов")
    author_id: int = Field(ge=1, description="Идентификатор существующего автора")
    genre: Genre = Field(description="Жанр")
    year: int = Field(ge=1450, le=CURRENT_YEAR, description="Год первой публикации")
    description: str | None = Field(default=None, max_length=1000, description="Описание")
    available: bool = Field(default=True, description="Можно ли взять книгу сейчас")

    @field_validator("isbn")
    @classmethod
    def isbn_is_valid(cls, value: str) -> str:
        return normalize_isbn(value)

    @field_validator("title")
    @classmethod
    def title_has_content(cls, value: str) -> str:
        return ensure_has_letters_or_digits(value)


class BookUpdate(BaseModel):
    """Все поля необязательны: обновляются только переданные."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=200)
    isbn: str | None = None
    author_id: int | None = Field(default=None, ge=1)
    genre: Genre | None = None
    year: int | None = Field(default=None, ge=1450, le=CURRENT_YEAR)
    description: str | None = Field(default=None, max_length=1000)
    available: bool | None = None

    @field_validator("isbn")
    @classmethod
    def isbn_is_valid(cls, value: str | None) -> str | None:
        return None if value is None else normalize_isbn(value)

    @field_validator("title")
    @classmethod
    def title_has_content(cls, value: str | None) -> str | None:
        return None if value is None else ensure_has_letters_or_digits(value)

    @model_validator(mode="after")
    def required_fields_not_null(self) -> "BookUpdate":
        for name in _NOT_NULLABLE:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} нельзя обнулить")
        return self


class BookRead(BookCreate):
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "id": 1,
                    "title": "Dune",
                    "isbn": "9780441013593",
                    "author_id": 1,
                    "genre": "scifi",
                    "year": 1965,
                    "description": "Роман о пустынной планете Арракис.",
                    "available": True,
                }
            ]
        },
    )

    id: int = Field(ge=1, description="Идентификатор книги")
