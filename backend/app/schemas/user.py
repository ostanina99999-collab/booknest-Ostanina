"""Схемы пользователя и токенов. Хеш пароля не входит ни в одну схему ответа."""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.schemas.validators import ensure_person_name

Role = Literal["reader", "librarian", "admin"]


class UserCreate(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [{"email": "student@booknest.test", "password": "Kniga2026", "full_name": "Айша Серикова"}]
        },
    )

    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=72, description="От 8 символов, буквы и цифры")
    full_name: str = Field(min_length=2, max_length=100)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def strong_enough(cls, value: str) -> str:
        if not re.search(r"[^\W\d_]", value) or not re.search(r"\d", value):
            raise ValueError("Пароль должен содержать и буквы, и цифры")
        if len(value.encode()) > 72:
            raise ValueError("Пароль слишком длинный: bcrypt учитывает только 72 байта")
        return value

    @field_validator("full_name")
    @classmethod
    def name_without_digits(cls, value: str) -> str:
        return ensure_person_name(value)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    role: Role


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"


class RefreshRequest(BaseModel):
    refresh_token: str


class AccessToken(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
