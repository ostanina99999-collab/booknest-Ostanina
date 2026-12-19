"""Единый формат ошибки API и исключения предметной области.

Любая ошибка приходит клиенту в виде {code, message, details, request_id}.
"""

from typing import Any

from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    code: str = Field(description="Машинный код ошибки", examples=["not_found"])
    message: str = Field(description="Текст, который можно показать пользователю", examples=["Книга 42 не найдена"])
    details: dict[str, Any] = Field(default_factory=dict, description="Подробности, например список полей")
    request_id: str = Field(description="Идентификатор запроса, тот же, что в заголовке X-Request-ID и в логе")


class AppError(Exception):
    status_code = 400
    code = "app_error"

    def __init__(
        self, message: str, *, details: dict[str, Any] | None = None, headers: dict[str, str] | None = None
    ) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}
        self.headers = headers or {}


class UnauthorizedError(AppError):
    status_code, code = 401, "unauthorized"

    def __init__(self, message: str) -> None:
        super().__init__(message, headers={"WWW-Authenticate": "Bearer"})


class ForbiddenError(AppError):
    status_code, code = 403, "forbidden"


class NotFoundError(AppError):
    status_code, code = 404, "not_found"


class ConflictError(AppError):
    status_code, code = 409, "conflict"


class UnprocessableError(AppError):
    status_code, code = 422, "validation_error"


class TooManyAttemptsError(AppError):
    status_code, code = 429, "too_many_attempts"


def error_doc(description: str) -> dict[str, Any]:
    """Фрагмент для параметра responses= : показывает код ошибки в Swagger UI."""
    return {"model": ErrorResponse, "description": description}


# Общие ответы эндпоинтов, доступных только библиотекарю
STAFF_ERRORS: dict[int | str, dict[str, Any]] = {
    401: error_doc("Нет действительного токена"),
    403: error_doc("Недостаточно прав: нужна роль librarian"),
}
