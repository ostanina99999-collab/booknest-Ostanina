"""Ресурс authors и вложенный список книг автора."""

from typing import Annotated

from fastapi import APIRouter, Path, Query, Response

from app.core.deps import AuthorRepoDep, BookRepoDep
from app.core.errors import conflict, error_doc, not_found
from app.core.pagination import Page, PaginationDep
from app.schemas.author import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.book import BookRead

router = APIRouter(prefix="/authors", tags=["authors"])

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
    repo: AuthorRepoDep,
    q: Annotated[str | None, Query(min_length=1, max_length=100, description="Поиск по имени")] = None,
) -> Page[AuthorRead]:
    return pagination.paginate(repo.list(q))


@router.get(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Автор по идентификатору",
    responses={404: error_doc("Автора с таким id нет")},
)
def get_author(author_id: AuthorId, repo: AuthorRepoDep) -> AuthorRead:
    author = repo.get(author_id)
    if author is None:
        raise not_found("Author", author_id)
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
    author_id: AuthorId, pagination: PaginationDep, authors: AuthorRepoDep, books: BookRepoDep
) -> Page[BookRead]:
    if authors.get(author_id) is None:
        raise not_found("Author", author_id)
    return pagination.paginate(books.list(author_id=author_id))


@router.post(
    "",
    response_model=AuthorRead,
    status_code=201,
    summary="Создать автора",
    description="Возвращает созданного автора с присвоенным `id`; адрес записи — в заголовке `Location`.",
    responses={422: error_doc("Нарушено ограничение схемы")},
)
def create_author(payload: AuthorCreate, response: Response, repo: AuthorRepoDep) -> AuthorRead:
    author = repo.add(payload)
    response.headers["Location"] = f"/api/v1/authors/{author.id}"
    return author


@router.patch(
    "/{author_id}",
    response_model=AuthorRead,
    status_code=200,
    summary="Частично обновить автора",
    description="Меняются только переданные поля.",
    responses={
        404: error_doc("Автора с таким id нет"),
        422: error_doc("Нарушено ограничение схемы"),
    },
)
def update_author(author_id: AuthorId, payload: AuthorUpdate, repo: AuthorRepoDep) -> AuthorRead:
    if repo.get(author_id) is None:
        raise not_found("Author", author_id)
    return repo.update(author_id, payload.model_dump(exclude_unset=True))


@router.delete(
    "/{author_id}",
    status_code=204,
    summary="Удалить автора",
    responses={
        404: error_doc("Автора с таким id нет"),
        409: error_doc("У автора есть книги: сначала удалите или перепривяжите их"),
    },
)
def delete_author(author_id: AuthorId, authors: AuthorRepoDep, books: BookRepoDep) -> Response:
    if authors.get(author_id) is None:
        raise not_found("Author", author_id)
    if books.has_books_of(author_id):
        raise conflict(f"Author {author_id} still has books")
    authors.delete(author_id)
    return Response(status_code=204)
