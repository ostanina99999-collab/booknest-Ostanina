"""Таблица прав: гость, читатель и библиотекарь × шесть операций (docs/permissions.md)."""

import pytest
from fastapi.testclient import TestClient

from app.models import Author, Book
from tests.conftest import Headers

API = "/api/v1"
#         операция        гость читатель библиотекарь
MATRIX = {
    "read_catalog": (200, 200, 200),
    "create_book": (401, 403, 201),
    "update_book": (401, 403, 200),
    "delete_book": (401, 403, 204),
    "list_loans": (401, 200, 200),
    "create_loan": (401, 201, 201),
}
CASES = [
    (role, operation, code)
    for operation, codes in MATRIX.items()
    for role, code in zip(("guest", "reader", "librarian"), codes, strict=True)
]


@pytest.mark.parametrize(("role", "operation", "expected"), CASES)
def test_permissions(
    client: TestClient,
    reader_auth: Headers,
    librarian_auth: Headers,
    author: Author,
    book: Book,
    role: str,
    operation: str,
    expected: int,
) -> None:
    headers = {"guest": {}, "reader": reader_auth, "librarian": librarian_auth}[role]
    new_book = {
        "title": "Solaris", "isbn": "9780156027601", "author_id": author.id, "genres": ["scifi"], "year": 1961,
    }  # fmt: skip
    calls = {
        "read_catalog": ("GET", "/books", None),
        "create_book": ("POST", "/books", new_book),
        "update_book": ("PATCH", f"/books/{book.id}", {"year": 1966}),
        "delete_book": ("DELETE", f"/books/{book.id}", None),
        "list_loans": ("GET", "/loans", None),
        "create_loan": ("POST", "/loans", {"book_id": book.id}),
    }
    method, path, body = calls[operation]
    assert client.request(method, API + path, json=body, headers=headers).status_code == expected
