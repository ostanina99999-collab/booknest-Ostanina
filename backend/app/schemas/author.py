"""Схемы автора: Create (вход), Update (частичное обновление), Read (выход)."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.validators import CURRENT_YEAR, ensure_person_name


class AuthorCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={"examples": [{"name": "Frank Herbert", "country": "USA", "birth_year": 1920}]},
    )

    name: str = Field(min_length=2, max_length=100, description="Имя автора")
    country: str | None = Field(default=None, max_length=60, description="Страна")
    birth_year: int | None = Field(default=None, ge=1000, le=CURRENT_YEAR, description="Год рождения")

    @field_validator("name")
    @classmethod
    def name_without_digits(cls, value: str) -> str:
        return ensure_person_name(value)


class AuthorUpdate(BaseModel):
    """Все поля необязательны: обновляются только переданные."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str | None = Field(default=None, min_length=2, max_length=100)
    country: str | None = Field(default=None, max_length=60)
    birth_year: int | None = Field(default=None, ge=1000, le=CURRENT_YEAR)

    @field_validator("name")
    @classmethod
    def name_without_digits(cls, value: str | None) -> str | None:
        return None if value is None else ensure_person_name(value)

    @model_validator(mode="after")
    def name_not_null(self) -> "AuthorUpdate":
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("name нельзя обнулить")
        return self


class AuthorRead(AuthorCreate):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={"examples": [{"id": 1, "name": "Frank Herbert", "country": "USA", "birth_year": 1920}]},
    )

    id: int = Field(ge=1, description="Идентификатор автора")
