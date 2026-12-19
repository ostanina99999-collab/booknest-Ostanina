"""Модели SQLAlchemy 2.0 для таблиц из db/schema.sql. Ограничения CHECK описаны в миграциях."""

from datetime import date, datetime

from sqlalchemy import (
    CHAR,
    Column,
    DateTime,
    ForeignKey,
    Index,
    SmallInteger,
    String,
    Table,
    Text,
    func,
    select,
    text,
    true,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, column_property, mapped_column, relationship


class Base(DeclarativeBase):
    pass


book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="RESTRICT"), primary_key=True),
)


class Author(Base):
    __tablename__ = "authors"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    country: Mapped[str | None] = mapped_column(String(60))
    birth_year: Mapped[int | None] = mapped_column(SmallInteger)


class Genre(Base):
    __tablename__ = "genres"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(10), server_default="reader")
    is_active: Mapped[bool] = mapped_column(server_default=true())
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    profile: Mapped["Profile"] = relationship(back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    full_name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str | None] = mapped_column(String(20))
    birth_date: Mapped[date | None]

    user: Mapped[User] = relationship(back_populates="profile")


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        Index("idx_loans_user_id", "user_id"),
        Index("idx_loans_overdue", "due_at", postgresql_where=text("returned_at IS NULL")),
        Index("idx_loans_active_book", "book_id", postgresql_where=text("returned_at IS NULL")),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="RESTRICT"))
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="RESTRICT"))
    loaned_at: Mapped[date] = mapped_column(server_default=func.current_date())
    due_at: Mapped[date]
    returned_at: Mapped[date | None]

    user: Mapped[User] = relationship()
    book: Mapped["Book"] = relationship()

    @property
    def user_email(self) -> str:
        return self.user.email


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    isbn: Mapped[str] = mapped_column(CHAR(13), unique=True)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id", ondelete="RESTRICT"))
    year: Mapped[int] = mapped_column("publication_year", SmallInteger)
    description: Mapped[str | None] = mapped_column(Text)
    total_copies: Mapped[int] = mapped_column(SmallInteger, server_default="1")

    author: Mapped[Author] = relationship()
    genre_links: Mapped[list[Genre]] = relationship(secondary=book_genres, order_by=Genre.code)

    # Сколько экземпляров на руках: считает база, отдельно это число нигде не хранится
    on_loan: Mapped[int] = column_property(
        select(func.count(Loan.id))
        .where(Loan.book_id == id, Loan.returned_at.is_(None))
        .correlate_except(Loan)
        .scalar_subquery()
    )

    @property
    def genres(self) -> list[str]:
        return [genre.code for genre in self.genre_links]

    @property
    def author_name(self) -> str:
        return self.author.name

    @property
    def available_copies(self) -> int:
        return self.total_copies - self.on_loan
