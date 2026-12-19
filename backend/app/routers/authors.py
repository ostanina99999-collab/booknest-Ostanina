"""Ресурс authors и вложенный список книг автора."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, Query, Response

from app.core.deps import STAFF, AuthorRepoDep, BookRepoDep, require_role
from app.core.errors import STAFF_ERRORS, ConflictError, NotFoundError, error_doc
from app.core.pagination import Page, PaginationDep
from app.db import DbDep
from app.models import Author
from app.schemas.author import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.book import BookRead

router = APIRouter(prefix="/authors", tags=["authors"])

staff_only = [Depends(require_role(*STAFF))]

AuthorId = Annotated[int, Path(ge=1, description="Идентификатор автора")]


@router.get(
    "",
    response_model=Page[AuthorRead],
    status_code=200,
    summary="Список авторов",
    description="Поиск по имени и пагинация. Ответ приходит в конверте `{items, total, page, size}`.",
    responses={422: error_doc("Недопустимый параметр запроса")},
)
def list_authors(
    pagination: PaginationDep,
    db: DbDep,
    repo: AuthorRepoDep,
    q: Annotated[str | None, Query(min_length=1, max_length=100, description="Поиск по имени")] = None,
) -> dict[str, Any]:
    return pagination.paginate(db, repo.query(q))


@router.get(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Автор по идентификатору",
    responses={404: error_doc("Автора с таким id нет")},
)
def get_author(author_id: AuthorId, repo: AuthorRepoDep) -> Author:
    author = repo.get(author_id)
    if author is None:
        raise NotFoundError(f"Автор {author_id} не найден")
    return author


@router.get(
    "/{author_id}/books",
    response_model=Page[BookRead],
    status_code=200,
    summary="Книги автора",
    description="Вложенный ресурс: книги, принадлежащие автору. Использует ту же пагинацию, что и `/books`.",
    responses={404: error_doc("Автора с таким id нет")},
)
def list_author_books(
    author_id: AuthorId, pagination: PaginationDep, db: DbDep, authors: AuthorRepoDep, books: BookRepoDep
) -> dict[str, Any]:
    if authors.get(author_id) is None:
        raise NotFoundError(f"Автор {author_id} не найден")
    return pagination.paginate(db, books.query(author_id=author_id))


@router.post(
    "",
    response_model=AuthorRead,
    status_code=201,
    summary="Создать автора",
    dependencies=staff_only,
    description="Возвращает созданного автора с присвоенным `id`; адрес записи — в заголовке `Location`.",
    responses={**STAFF_ERRORS, 422: error_doc("Нарушено ограничение схемы")},
)
def create_author(payload: AuthorCreate, response: Response, repo: AuthorRepoDep) -> Author:
    author = repo.add(payload.model_dump())
    response.headers["Location"] = f"/api/v1/authors/{author.id}"
    return author


@router.patch(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Частично обновить автора",
    dependencies=staff_only,
    description="Меняются только переданные поля.",
    responses={
        **STAFF_ERRORS,
        404: error_doc("Автора с таким id нет"),
        422: error_doc("Нарушено ограничение схемы"),
    },
)
def update_author(author_id: AuthorId, payload: AuthorUpdate, repo: AuthorRepoDep) -> Author:
    author = repo.get(author_id)
    if author is None:
        raise NotFoundError(f"Автор {author_id} не найден")
    return repo.update(author, payload.model_dump(exclude_unset=True))


@router.delete(
    "/{author_id}",
    status_code=204,
    summary="Удалить автора",
    dependencies=staff_only,
    responses={
        **STAFF_ERRORS,
        404: error_doc("Автора с таким id нет"),
        409: error_doc("У автора есть книги: сначала удалите или перепривяжите их"),
    },
)
def delete_author(author_id: AuthorId, authors: AuthorRepoDep, books: BookRepoDep) -> Response:
    author = authors.get(author_id)
    if author is None:
        raise NotFoundError(f"Автор {author_id} не найден")
    if books.has_books_of(author_id):
        raise ConflictError("У автора есть книги: сначала удалите их")
    authors.delete(author)
    return Response(status_code=204)
