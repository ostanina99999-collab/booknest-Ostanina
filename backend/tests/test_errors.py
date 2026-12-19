"""Единый формат ошибки, request_id и отсутствие внутренних подробностей в ответах."""

import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.core.deps import get_book_repo
from app.main import app
from tests.conftest import Headers

API = "/api/v1"


def check_shape(response: object, status: int, code: str) -> dict[str, object]:
    assert response.status_code == status
    body = response.json()
    assert set(body) == {"code", "message", "details", "request_id"}
    assert body["code"] == code
    assert body["request_id"] == response.headers["x-request-id"]
    return body


def test_every_error_has_the_same_shape(client: TestClient, reader_auth: Headers, librarian_auth: Headers) -> None:
    check_shape(client.get(f"{API}/loans"), 401, "unauthorized")
    check_shape(client.delete(f"{API}/books/1", headers=reader_auth), 403, "forbidden")
    check_shape(client.get(f"{API}/books/999999"), 404, "not_found")
    check_shape(client.get(f"{API}/no-such-page"), 404, "not_found")
    body = check_shape(
        client.post(f"{API}/books", json={"title": "X"}, headers=librarian_auth), 422, "validation_error"
    )
    assert {f["field"] for f in body["details"]["fields"]} == {"isbn", "author_id", "genres", "year"}


def test_validation_error_does_not_echo_password(client: TestClient) -> None:
    payload = {"email": "a@b.kz", "password": "secret", "full_name": "Test User"}
    assert "secret" not in client.post(f"{API}/auth/register", json=payload).text


@pytest.mark.parametrize(
    ("error", "status", "code"),
    [
        (RuntimeError("boom: /srv/app/secret.py"), 500, "internal_error"),
        (OperationalError("SELECT 1", {}, Exception("connection to 10.0.0.5 refused")), 503, "service_unavailable"),
    ],
)
def test_internal_details_go_to_log_only(
    client: TestClient, caplog: pytest.LogCaptureFixture, error: Exception, status: int, code: str
) -> None:
    def broken() -> None:
        raise error

    app.dependency_overrides[get_book_repo] = broken
    with caplog.at_level(logging.ERROR, "booknest.errors"):
        response = client.get(f"{API}/books")
    body = check_shape(response, status, code)
    assert "secret.py" not in response.text and "10.0.0.5" not in response.text
    assert str(body["request_id"]) in caplog.text  # по этому номеру ошибку находят в журнале
