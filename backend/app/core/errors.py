"""Единые описания ошибок для документации и вспомогательные функции."""

from typing import Any

from fastapi import HTTPException
from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    """Тело ответа при ошибках 404, 409 и ручных 422."""

    detail: str = Field(description="Что пошло не так", examples=["Book with id 42 not found"])


def not_found(entity: str, entity_id: int) -> HTTPException:
    return HTTPException(status_code=404, detail=f"{entity} with id {entity_id} not found")


def conflict(message: str) -> HTTPException:
    return HTTPException(status_code=409, detail=message)


def unprocessable(message: str) -> HTTPException:
    return HTTPException(status_code=422, detail=message)


def error_doc(description: str) -> dict[str, Any]:
    """Фрагмент для параметра responses= : показывает код ошибки в Swagger UI."""
    return {"model": ErrorResponse, "description": description}


# Общие ответы эндпоинтов, доступных только библиотекарю
STAFF_ERRORS: dict[int | str, dict[str, Any]] = {
    401: error_doc("Нет действительного токена"),
    403: error_doc("Недостаточно прав: нужна роль librarian"),
}
