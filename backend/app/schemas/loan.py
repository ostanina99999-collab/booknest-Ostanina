"""Схемы выдачи книги."""

from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

MAX_LOAN_DAYS = 30


class LoanCreate(BaseModel):
    book_id: int = Field(ge=1)
    due_at: date | None = Field(default=None, description="Вернуть до; по умолчанию через 14 дней")

    @field_validator("due_at")
    @classmethod
    def due_in_range(cls, value: date | None) -> date | None:
        if value is not None and not date.today() < value <= date.today() + timedelta(days=MAX_LOAN_DAYS):
            raise ValueError(f"Срок возврата: от завтрашнего дня до {MAX_LOAN_DAYS} дней вперёд")
        return value


class LoanUpdate(BaseModel):
    returned: Literal[True] = Field(description="Отметить возврат")


class LoanBook(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class LoanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    user_email: str
    book: LoanBook
    loaned_at: date
    due_at: date
    returned_at: date | None
