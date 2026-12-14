"""Хранилище авторов в памяти."""

from typing import Any

from app.repositories.base import MemoryStore
from app.schemas.author import AuthorCreate, AuthorRead


class AuthorRepository(MemoryStore[AuthorRead]):
    def list(self, q: str | None = None) -> list[AuthorRead]:
        items = sorted(self._items.values(), key=lambda a: a.name.lower())
        if q:
            needle = q.lower()
            items = [a for a in items if needle in a.name.lower()]
        return items

    def add(self, payload: AuthorCreate) -> AuthorRead:
        author = AuthorRead(id=self._allocate_id(), **payload.model_dump())
        self._items[author.id] = author
        return author

    def update(self, author_id: int, changes: dict[str, Any]) -> AuthorRead:
        author = self._items[author_id].model_copy(update=changes)
        self._items[author_id] = author
        return author
