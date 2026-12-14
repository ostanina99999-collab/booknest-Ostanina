"""Собственные проверки данных. Используются в схемах Create и Update."""

import re
from datetime import date

CURRENT_YEAR = date.today().year


def normalize_isbn(value: str) -> str:
    """ISBN-13: убираем дефисы и пробелы, проверяем длину и контрольную цифру."""
    digits = re.sub(r"[\s-]", "", value)
    if not re.fullmatch(r"\d{13}", digits):
        raise ValueError("ISBN должен состоять из 13 цифр (дефисы допускаются)")
    total = sum(int(d) * (1 if i % 2 == 0 else 3) for i, d in enumerate(digits[:12]))
    if (10 - total % 10) % 10 != int(digits[12]):
        raise ValueError("Неверная контрольная цифра ISBN")
    return digits


def ensure_has_letters_or_digits(value: str) -> str:
    """Название не может состоять только из знаков препинания."""
    if not re.search(r"\w", value):
        raise ValueError("Значение должно содержать буквы или цифры")
    return value


def ensure_person_name(value: str) -> str:
    """Имя автора: без цифр."""
    if re.search(r"\d", value):
        raise ValueError("Имя не должно содержать цифры")
    return value
