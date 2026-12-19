"""Ресурс books: список, детали, создание, частичное обновление, удаление."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.deps import STAFF, AuthorRepoDep, BookRepoDep, require_role
from app.core.errors import STAFF_ERRORS, ConflictError, NotFoundError, UnprocessableError, error_doc
from app.core.pagination import Page, PaginationDep
from app.db import DbDep
from app.models import Book
from app.schemas.book import BookCreate, BookRead, BookSort, BookUpdate, Genre

router = APIRouter(prefix="/books", tags=["books"])

staff_only = [Depends(require_role(*STAFF))]

BookId = Annotated[int, Path(ge=1, description="Идентификатор книги")]


@router.get(
    "",
    response_model=Page[BookRead],
    status_code=200,
    summary="Список книг",
    description="Поиск, фильтры, сортировка и пагинация. Ответ приходит в конверте `{items, total, page, size}`.",
    responses={422: error_doc("Недопустимый параметр запроса (например, size=0 или неизвестный sort)")},
)
def list_books(
    pagination: PaginationDep,
    db: DbDep,
    repo: BookRepoDep,
    q: Annotated[
        str | None, Query(min_length=1, max_length=100, description="Поиск по названию, автору и описанию")
    ] = None,
    genre: Annotated[Genre | None, Query(description="Фильтр по жанру")] = None,
    available_only: Annotated[bool, Query(description="Только книги, доступные сейчас")] = False,
    sort: Annotated[BookSort, Query(description="Сортировка; минус означает убывание")] = "title",
) -> dict[str, Any]:
    return pagination.paginate(db, repo.query(q=q, genre=genre, available_only=available_only, sort=sort))


@router.get(
    "/{book_id}",
    response_model=BookRead,
    status_code=200,
    summary="Книга по идентификатору",
    responses={404: error_doc("Книги с таким id нет")},
)
def get_book(book_id: BookId, repo: BookRepoDep) -> Book:
    book = repo.get(book_id)
    if book is None:
        raise NotFoundError(f"Книга {book_id} не найдена")
    return book


@router.post(
    "",
    response_model=BookRead,
    status_code=201,
    summary="Создать книгу",
    dependencies=staff_only,
    description="Возвращает созданную книгу с присвоенным `id`; адрес новой записи — в заголовке `Location`.",
    responses={
        **STAFF_ERRORS,
        409: error_doc("Книга с таким ISBN уже существует"),
        422: error_doc("Нарушено ограничение схемы или указан несуществующий автор"),
    },
)
def create_book(payload: BookCreate, response: Response, repo: BookRepoDep, authors: AuthorRepoDep) -> Book:
    if authors.get(payload.author_id) is None:
        raise UnprocessableError(f"Автора {payload.author_id} нет в базе")
    if repo.find_by_isbn(payload.isbn) is not None:
        raise ConflictError(f"Книга с ISBN {payload.isbn} уже есть в каталоге")
    book = repo.add(payload.model_dump())
    response.headers["Location"] = f"/api/v1/books/{book.id}"
    return book


@router.patch(
    "/{book_id}",
    response_model=BookRead,
    status_code=200,
    summary="Частично обновить книгу",
    dependencies=staff_only,
    description="Меняются только переданные поля, остальные остаются прежними.",
    responses={
        **STAFF_ERRORS,
        404: error_doc("Книги с таким id нет"),
        409: error_doc("ISBN уже принадлежит другой книге"),
        422: error_doc("Нарушено ограничение схемы или указан несуществующий автор"),
    },
)
def update_book(book_id: BookId, payload: BookUpdate, repo: BookRepoDep, authors: AuthorRepoDep) -> Book:
    book = repo.get(book_id)
    if book is None:
        raise NotFoundError(f"Книга {book_id} не найдена")
    changes = payload.model_dump(exclude_unset=True)
    if "author_id" in changes and authors.get(changes["author_id"]) is None:
        raise UnprocessableError(f"Автора {changes['author_id']} нет в базе")
    if "isbn" in changes:
        owner = repo.find_by_isbn(changes["isbn"])
        if owner is not None and owner.id != book_id:
            raise ConflictError(f"Книга с ISBN {changes['isbn']} уже есть в каталоге")
    if changes.get("total_copies", book.total_copies) < book.on_loan:
        raise ConflictError(f"На руках уже {book.on_loan} экз.: меньше указать нельзя")
    return repo.update(book, changes)


@router.delete(
    "/{book_id}",
    status_code=204,
    summary="Удалить книгу",
    dependencies=staff_only,
    responses={**STAFF_ERRORS, 404: error_doc("Книги с таким id нет"), 409: error_doc("У книги есть выдачи")},
)
def delete_book(book_id: BookId, repo: BookRepoDep) -> Response:
    book = repo.get(book_id)
    if book is None:
        raise NotFoundError(f"Книга {book_id} не найдена")
    if repo.has_loans(book_id):
        raise ConflictError("У книги есть история выдач, удалить её нельзя")
    repo.delete(book)
    return Response(status_code=204)
