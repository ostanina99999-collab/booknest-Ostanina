"""Хранилище книг в памяти."""

from typing import Any

from app.repositories.base import MemoryStore
from app.schemas.book import BookCreate, BookRead, BookSort, Genre


class BookRepository(MemoryStore[BookRead]):
    def list(
        self,
        *,
        q: str | None = None,
        genre: Genre | None = None,
        available_only: bool = False,
        author_id: int | None = None,
        sort: BookSort = "title",
    ) -> list[BookRead]:
        items = list(self._items.values())
        if q:
            needle = q.lower()
            items = [b for b in items if needle in b.title.lower() or needle in (b.description or "").lower()]
        if genre:
            items = [b for b in items if b.genre == genre]
        if available_only:
            items = [b for b in items if b.available]
        if author_id is not None:
            items = [b for b in items if b.author_id == author_id]

        descending = sort.startswith("-")
        field = sort.lstrip("-")
        if field == "year":
            return sorted(items, key=lambda b: (b.year, b.id), reverse=descending)
        return sorted(items, key=lambda b: (b.title.lower(), b.id), reverse=descending)

    def find_by_isbn(self, isbn: str) -> BookRead | None:
        return next((b for b in self._items.values() if b.isbn == isbn), None)

    def has_books_of(self, author_id: int) -> bool:
        return any(b.author_id == author_id for b in self._items.values())

    def add(self, payload: BookCreate) -> BookRead:
        book = BookRead(id=self._allocate_id(), **payload.model_dump())
        self._items[book.id] = book
        return book

    def update(self, book_id: int, changes: dict[str, Any]) -> BookRead:
        book = self._items[book_id].model_copy(update=changes)
        self._items[book_id] = book
        return book
