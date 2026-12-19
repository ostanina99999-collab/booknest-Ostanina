"""Пароли (bcrypt) и токены (JWT, HS256)."""

from datetime import UTC, datetime, timedelta
from typing import Any, Literal

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.config import settings

ALGORITHM = "HS256"
TokenType = Literal["access", "refresh"]

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
# Хеш случайной строки: проверяется, когда пользователя нет, чтобы время ответа не выдавало это
DUMMY_HASH = pwd.hash("no-such-user")


class InvalidTokenError(Exception):
    """Подпись не сошлась, срок истёк или тип токена не тот."""


def hash_password(raw: str) -> str:
    return pwd.hash(raw)  # соль создаётся автоматически и хранится внутри хеша


def verify_password(raw: str, hashed: str) -> bool:
    if pwd.identify(hashed) is None:  # заглушка вместо хеша: войти нельзя
        return False
    return pwd.verify(raw, hashed)


def _encode(claims: dict[str, Any], token_type: TokenType, ttl: timedelta) -> str:
    now = datetime.now(UTC)
    # Payload подписан, но НЕ зашифрован: его прочитает любой, секретов здесь быть не должно
    return jwt.encode({**claims, "type": token_type, "iat": now, "exp": now + ttl}, settings.secret_key, ALGORITHM)


def create_access_token(user_id: int, role: str) -> str:
    return _encode({"sub": str(user_id), "role": role}, "access", timedelta(minutes=settings.access_ttl_min))


def create_refresh_token(user_id: int) -> str:
    return _encode({"sub": str(user_id)}, "refresh", timedelta(days=settings.refresh_ttl_days))


def decode_token(token: str, expected_type: TokenType) -> int:
    """Проверяет подпись, срок и тип; возвращает id пользователя."""
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
        if payload.get("type") != expected_type:
            raise InvalidTokenError("Неверный тип токена")
        return int(payload["sub"])
    except (JWTError, KeyError, ValueError) as error:
        raise InvalidTokenError("Недействительный или истёкший токен") from error
