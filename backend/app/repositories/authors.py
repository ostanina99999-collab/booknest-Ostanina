"""Запросы к таблице authors."""

from typing import Any

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models import Author


class AuthorRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def query(self, q: str | None = None) -> Select[tuple[Author]]:
        stmt = select(Author).order_by(func.lower(Author.name), Author.id)
        if q:
            stmt = stmt.where(Author.name.icontains(q, autoescape=True))
        return stmt

    def get(self, author_id: int) -> Author | None:
        return self.db.get(Author, author_id)

    def add(self, data: dict[str, Any]) -> Author:
        author = Author(**data)
        self.db.add(author)
        self.db.commit()
        return author

    def update(self, author: Author, changes: dict[str, Any]) -> Author:
        for name, value in changes.items():
            setattr(author, name, value)
        self.db.commit()
        return author

    def delete(self, author: Author) -> None:
        self.db.delete(author)
        self.db.commit()
