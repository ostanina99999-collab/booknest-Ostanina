"""Централизованные обработчики: все исключения превращаются в единый формат ошибки."""

import logging
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from starlette.exceptions import HTTPException

from app.core.errors import AppError
from app.core.middleware import REQUEST_ID_HEADER

logger = logging.getLogger("booknest.errors")
HTTP_CODES = {404: ("not_found", "Такого адреса нет"), 405: ("method_not_allowed", "Метод не поддерживается")}


def _respond(
    request: Request, status: int, code: str, message: str, details: dict[str, Any] | None = None, **headers: str
) -> JSONResponse:
    request_id = request.state.request_id
    content = {"code": code, "message": message, "details": details or {}, "request_id": request_id}
    return JSONResponse(content, status, headers={**headers, REQUEST_ID_HEADER: request_id})


def app_error(request: Request, exc: AppError) -> JSONResponse:
    logger.warning("request_id=%s %s: %s", request.state.request_id, exc.code, exc.message)
    return _respond(request, exc.status_code, exc.code, exc.message, exc.details, **exc.headers)


def validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Присланные значения не возвращаем и не пишем в лог: среди них может быть пароль
    fields = [
        {"field": ".".join(str(p) for p in e["loc"][1:]), "message": e["msg"].removeprefix("Value error, ")}
        for e in exc.errors()
    ]
    logger.warning("request_id=%s validation_error: %s", request.state.request_id, [f["field"] for f in fields])
    return _respond(request, 422, "validation_error", "Проверьте правильность заполнения полей", {"fields": fields})


def http_error(request: Request, exc: HTTPException) -> JSONResponse:
    code, message = HTTP_CODES.get(exc.status_code, ("http_error", str(exc.detail)))
    return _respond(request, exc.status_code, code, message, **(exc.headers or {}))


def database_error(request: Request, exc: OperationalError) -> JSONResponse:
    logger.error("request_id=%s database unavailable: %s", request.state.request_id, exc.orig)
    return _respond(request, 503, "service_unavailable", "Сервис временно недоступен. Попробуйте позже.")


def unhandled_error(request: Request, exc: Exception) -> JSONResponse:
    # В лог — всё, клиенту — ничего внутреннего
    logger.error("request_id=%s unhandled error", request.state.request_id, exc_info=exc)
    return _respond(request, 500, "internal_error", "Внутренняя ошибка сервера")


def register_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error)
    app.add_exception_handler(RequestValidationError, validation_error)
    app.add_exception_handler(HTTPException, http_error)
    app.add_exception_handler(OperationalError, database_error)
    app.add_exception_handler(Exception, unhandled_error)
