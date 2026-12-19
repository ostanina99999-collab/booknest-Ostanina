"""Выдачи: главное бизнес-правило и доступ только к своим записям."""

from collections.abc import Callable
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from app.models import Book, User
from tests.conftest import Headers, bearer

LOANS = "/api/v1/loans"


def test_cannot_issue_book_without_free_copies(
    client: TestClient, reader_auth: Headers, make_user: Callable[..., User], book: Book
) -> None:
    other = bearer(make_user("other@booknest.test"))
    assert client.post(LOANS, json={"book_id": book.id}, headers=other).status_code == 201
    refused = client.post(LOANS, json={"book_id": book.id}, headers=reader_auth)
    assert refused.status_code == 409
    assert refused.json()["code"] == "conflict"


def test_returned_book_can_be_issued_again(client: TestClient, reader_auth: Headers, book: Book) -> None:
    loan = client.post(LOANS, json={"book_id": book.id}, headers=reader_auth).json()
    url = f"{LOANS}/{loan['id']}"
    assert client.patch(url, json={"returned": True}, headers=reader_auth).json()["returned_at"]
    assert client.patch(url, json={"returned": True}, headers=reader_auth).status_code == 409  # второй возврат
    assert client.post(LOANS, json={"book_id": book.id}, headers=reader_auth).status_code == 201


def test_foreign_loan_returns_404(
    client: TestClient, reader_auth: Headers, librarian_auth: Headers, make_user: Callable[..., User], book: Book
) -> None:
    other = bearer(make_user("other@booknest.test"))
    loan = client.post(LOANS, json={"book_id": book.id}, headers=other).json()
    url = f"{LOANS}/{loan['id']}"
    assert client.get(url, headers=reader_auth).status_code == 404  # не 403: существование не подтверждаем
    assert client.patch(url, json={"returned": True}, headers=reader_auth).status_code == 404
    assert client.get(url, headers=librarian_auth).status_code == 200
    assert client.get(LOANS, headers=reader_auth).json()["total"] == 0
    assert client.get(LOANS, headers=librarian_auth).json()["total"] == 1


@pytest.mark.parametrize("days", [0, -1, 31])
def test_due_date_out_of_range_returns_422(client: TestClient, reader_auth: Headers, book: Book, days: int) -> None:
    payload = {"book_id": book.id, "due_at": str(date.today() + timedelta(days=days))}
    assert client.post(LOANS, json=payload, headers=reader_auth).status_code == 422


def test_unknown_book_returns_404(client: TestClient, reader_auth: Headers) -> None:
    assert client.post(LOANS, json={"book_id": 999999}, headers=reader_auth).status_code == 404


def test_book_with_history_cannot_be_deleted(
    client: TestClient, reader_auth: Headers, librarian_auth: Headers, book: Book
) -> None:
    client.post(LOANS, json={"book_id": book.id}, headers=reader_auth)
    assert client.delete(f"/api/v1/books/{book.id}", headers=librarian_auth).status_code == 409
