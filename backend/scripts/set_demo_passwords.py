"""Задаёт демо-пользователям из db/seed.sql настоящий bcrypt-хеш.

Пароль берётся из переменной DEMO_PASSWORD (файл .env), в коде его нет.
Запуск из папки backend: python scripts/set_demo_passwords.py
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from sqlalchemy import select  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.db import SessionLocal  # noqa: E402
from app.models import User  # noqa: E402

password = os.getenv("DEMO_PASSWORD", "")
if len(password) < 8:
    sys.exit("Задайте DEMO_PASSWORD (не короче 8 символов) в файле .env")

with SessionLocal() as db:
    users = db.scalars(select(User).where(User.email.like("%@booknest.test"), ~User.password_hash.like("$2%"))).all()
    for user in users:
        user.password_hash = hash_password(password)  # у каждого своя соль, поэтому хеши разные
    db.commit()
print(f"Обновлено пользователей: {len(users)}")
