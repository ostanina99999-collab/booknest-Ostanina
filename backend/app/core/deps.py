"""Зависимости: единые на процесс хранилища в памяти."""

from typing import Annotated

from fastapi import Depends

from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository

_authors = AuthorRepository()
_books = BookRepository()


def get_author_repo() -> AuthorRepository:
    return _authors


def get_book_repo() -> BookRepository:
    return _books


AuthorRepoDep = Annotated[AuthorRepository, Depends(get_author_repo)]
BookRepoDep = Annotated[BookRepository, Depends(get_book_repo)]
