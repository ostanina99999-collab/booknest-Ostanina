"""Запросы к таблице books. Фильтры, сортировка и пагинация выполняются в базе."""

from typing import Any

from sqlalchemy import Select, exists, func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models import Author, Book, Genre, Loan
from app.schemas.book import BookSort

# Автор — одним JOIN, жанры — одним дополнительным запросом: список не порождает N+1
EAGER = (joinedload(Book.author), selectinload(Book.genre_links))


class BookRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def query(
        self,
        *,
        q: str | None = None,
        genre: str | None = None,
        available_only: bool = False,
        author_id: int | None = None,
        sort: BookSort = "title",
    ) -> Select[tuple[Book]]:
        stmt = select(Book).options(*EAGER)
        if q:
            # Значение передаётся параметром, строка запроса не склеивается
            stmt = stmt.where(
                or_(
                    Book.title.icontains(q, autoescape=True),
                    Book.description.icontains(q, autoescape=True),
                    Book.author.has(Author.name.icontains(q, autoescape=True)),
                )
            )
        if genre:
            stmt = stmt.where(Book.genre_links.any(Genre.code == genre))
        if available_only:
            stmt = stmt.where(Book.on_loan < Book.total_copies)
        if author_id is not None:
            stmt = stmt.where(Book.author_id == author_id)

        column = Book.year if sort.endswith("year") else func.lower(Book.title)
        return stmt.order_by(column.desc() if sort.startswith("-") else column.asc(), Book.id)

    def get(self, book_id: int) -> Book | None:
        return self.db.scalar(
            select(Book).where(Book.id == book_id).options(*EAGER).execution_options(populate_existing=True)
        )

    def lock(self, book_id: int) -> Book | None:
        """SELECT ... FOR UPDATE: две одновременные выдачи одной книги выполняются по очереди."""
        return self.db.scalar(
            select(Book).where(Book.id == book_id).with_for_update(of=Book).execution_options(populate_existing=True)
        )

    def find_by_isbn(self, isbn: str) -> Book | None:
        return self.db.scalar(select(Book).where(Book.isbn == isbn))

    def has_books_of(self, author_id: int) -> bool:
        return bool(self.db.scalar(select(exists().where(Book.author_id == author_id))))

    def has_loans(self, book_id: int) -> bool:
        return bool(self.db.scalar(select(exists().where(Loan.book_id == book_id))))

    def _genres(self, codes: list[str]) -> list[Genre]:
        return list(self.db.scalars(select(Genre).where(Genre.code.in_(codes))))

    def add(self, data: dict[str, Any]) -> Book:
        codes = data.pop("genres")
        book = Book(**data, genre_links=self._genres(codes))
        self.db.add(book)
        self.db.commit()
        return self.get(book.id)  # type: ignore[return-value]

    def update(self, book: Book, changes: dict[str, Any]) -> Book:
        if "genres" in changes:
            book.genre_links = self._genres(changes.pop("genres"))
        for name, value in changes.items():
            setattr(book, name, value)
        self.db.commit()
        return self.get(book.id)  # type: ignore[return-value]

    def delete(self, book: Book) -> None:
        self.db.delete(book)
        self.db.commit()
