"""Ограничение неудачных попыток входа: не больше 5 за 5 минут для пары «адрес + e-mail».

Счётчик хранится в памяти процесса: для одного экземпляра сервера этого достаточно.
"""

import time
from collections import defaultdict

from app.core.errors import TooManyAttemptsError


class LoginLimiter:
    def __init__(self, attempts: int = 5, window_sec: int = 300) -> None:
        self.attempts = attempts
        self.window = window_sec
        self._failures: dict[str, list[float]] = defaultdict(list)

    def check(self, key: str) -> None:
        now = time.monotonic()
        recent = [t for t in self._failures.pop(key, []) if now - t < self.window]
        if recent:
            self._failures[key] = recent
        if len(recent) >= self.attempts:
            wait = int(self.window - (now - recent[0])) + 1
            raise TooManyAttemptsError(
                "Слишком много попыток входа. Попробуйте позже.", headers={"Retry-After": str(wait)}
            )

    def fail(self, key: str) -> None:
        self._failures[key].append(time.monotonic())

    def reset(self, key: str | None = None) -> None:
        if key is None:
            self._failures.clear()
        else:
            self._failures.pop(key, None)


login_limiter = LoginLimiter()
