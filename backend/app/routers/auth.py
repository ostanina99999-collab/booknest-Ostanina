"""Регистрация, вход, обновление токена и текущий пользователь."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import CurrentUser, UserRepoDep
from app.core.errors import conflict, error_doc
from app.core.rate_limit import login_limiter
from app.core.security import (
    DUMMY_HASH,
    InvalidTokenError,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import User
from app.schemas.user import AccessToken, RefreshRequest, TokenPair, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=201,
    summary="Регистрация читателя",
    description="Роль всегда `reader`: назначить себе другую роль через запрос нельзя.",
    responses={409: error_doc("E-mail уже занят"), 422: error_doc("Слабый пароль или неверный e-mail")},
)
def register(payload: UserCreate, users: UserRepoDep) -> User:
    if users.find_by_email(payload.email) is not None:
        raise conflict("Пользователь с таким e-mail уже зарегистрирован")
    return users.add(email=payload.email, password_hash=hash_password(payload.password), full_name=payload.full_name)


@router.post(
    "/token",
    response_model=TokenPair,
    summary="Вход (OAuth2 password flow)",
    responses={401: error_doc("Неверный e-mail или пароль"), 429: error_doc("Слишком много неудачных попыток")},
)
def login(request: Request, form: Annotated[OAuth2PasswordRequestForm, Depends()], users: UserRepoDep) -> TokenPair:
    email = form.username.strip().lower()
    key = f"{request.client.host if request.client else '-'}|{email}"
    login_limiter.check(key)

    user = users.find_by_email(email)
    password_ok = verify_password(form.password, user.password_hash if user else DUMMY_HASH)
    if user is None or not password_ok or not user.is_active:
        login_limiter.fail(key)
        # Один текст на все случаи: по ответу нельзя узнать, есть ли такой e-mail
        raise HTTPException(401, "Неверный e-mail или пароль", headers={"WWW-Authenticate": "Bearer"})

    login_limiter.reset(key)
    return TokenPair(access_token=create_access_token(user.id, user.role), refresh_token=create_refresh_token(user.id))


@router.post(
    "/refresh",
    response_model=AccessToken,
    summary="Новый access-токен по refresh-токену",
    responses={401: error_doc("Refresh-токен недействителен или истёк")},
)
def refresh(payload: RefreshRequest, users: UserRepoDep) -> AccessToken:
    try:
        user = users.get(decode_token(payload.refresh_token, "refresh"))
    except InvalidTokenError:
        user = None
    if user is None or not user.is_active:
        raise HTTPException(401, "Сессия истекла, войдите снова", headers={"WWW-Authenticate": "Bearer"})
    return AccessToken(access_token=create_access_token(user.id, user.role))


@router.get("/me", response_model=UserRead, summary="Текущий пользователь", responses={401: error_doc("Нет токена")})
def me(user: CurrentUser) -> User:
    return user
