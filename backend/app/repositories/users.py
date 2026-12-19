"""Запросы к таблицам users и profiles."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Profile, User


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def find_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def add(self, *, email: str, password_hash: str, full_name: str) -> User:
        user = User(email=email, password_hash=password_hash, role="reader", profile=Profile(full_name=full_name))
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
