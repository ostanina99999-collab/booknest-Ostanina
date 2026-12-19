"""Схемы книги: Create (вход), Update (частичное обновление), Read (выход)."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.validators import (
    CURRENT_YEAR,
    ensure_has_letters_or_digits,
    normalize_isbn,
)

Genre = Literal["novel", "romance", "fantasy", "detective", "scifi"]
GenreList = Annotated[list[Genre], Field(min_length=1, max_length=5, description="Жанры (связь M:N)")]
BookSort = Literal["title", "-title", "year", "-year"]

# Поля, которые нельзя явно обнулить через PATCH (description можно)
_NOT_NULLABLE = ("title", "isbn", "author_id", "genres", "year", "total_copies")


class BookCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Dune",
                    "isbn": "978-0-441-01359-3",
                    "author_id": 1,
                    "genres": ["scifi", "novel"],
                    "year": 1965,
                    "description": "Роман о пустынной планете Арракис.",
                    "total_copies": 3,
                }
            ]
        },
    )

    title: str = Field(min_length=1, max_length=200, description="Название")
    isbn: str = Field(description="ISBN-13, дефисы допускаются; хранится без дефисов")
    author_id: int = Field(ge=1, description="Идентификатор существующего автора")
    genres: GenreList
    year: int = Field(ge=1450, le=CURRENT_YEAR, description="Год первой публикации")
    description: str | None = Field(default=None, max_length=1000, description="Описание")
    total_copies: int = Field(default=1, ge=1, le=100, description="Сколько экземпляров в библиотеке")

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
    genres: GenreList | None = None
    year: int | None = Field(default=None, ge=1450, le=CURRENT_YEAR)
    description: str | None = Field(default=None, max_length=1000)
    total_copies: int | None = Field(default=None, ge=1, le=100)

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


class BookRead(BaseModel):
    """Ответ сервера: добавлены id, имя автора и число свободных экземпляров."""

    model_config = ConfigDict(from_attributes=True)

    id: int = Field(ge=1, description="Идентификатор книги")
    title: str
    isbn: str
    author_id: int
    author_name: str
    genres: list[Genre]
    year: int
    description: str | None
    total_copies: int
    available_copies: int = Field(description="Сколько экземпляров можно взять сейчас (вычисляется)")
