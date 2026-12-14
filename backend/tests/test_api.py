"""Проверка всех веток API: 200, 201, 204, 404, 409, 422."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.core.deps import get_author_repo, get_book_repo
from app.main import app

API = "/api/v1"
ISBN_A = "978-0-441-01359-3"
ISBN_B = "9780547928227"


@pytest.fixture
def client() -> Iterator[TestClient]:
    get_author_repo().clear()
    get_book_repo().clear()
    yield TestClient(app)  # без with: события запуска (демо-данные) не выполняются


def make_author(client: TestClient, name: str = "Frank Herbert") -> int:
    response = client.post(f"{API}/authors", json={"name": name, "country": "USA"})
    assert response.status_code == 201
    return int(response.json()["id"])


def book_payload(author_id: int, **overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "title": "Dune",
        "isbn": ISBN_A,
        "author_id": author_id,
        "genre": "scifi",
        "year": 1965,
    }
    return {**data, **overrides}


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_book_returns_201_and_location(client: TestClient) -> None:
    author_id = make_author(client)
    response = client.post(f"{API}/books", json=book_payload(author_id))
    assert response.status_code == 201
    body = response.json()
    assert body["id"] == 1
    assert body["isbn"] == "9780441013593"  # дефисы убраны
    assert body["available"] is True
    assert response.headers["location"] == f"{API}/books/1"


def test_duplicate_isbn_returns_409(client: TestClient) -> None:
    author_id = make_author(client)
    client.post(f"{API}/books", json=book_payload(author_id))
    response = client.post(f"{API}/books", json=book_payload(author_id, title="Other", isbn="9780441013593"))
    assert response.status_code == 409


@pytest.mark.parametrize(
    "overrides",
    [
        {"title": ""},
        {"title": "!!!"},
        {"isbn": "123"},
        {"isbn": "9780441013594"},  # неверная контрольная цифра
        {"genre": "poetry"},
        {"year": 1200},
        {"year": 3000},
        {"description": "x" * 1001},
    ],
)
def test_constraint_violation_returns_422(client: TestClient, overrides: dict[str, object]) -> None:
    author_id = make_author(client)
    response = client.post(f"{API}/books", json=book_payload(author_id, **overrides))
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_missing_required_field_returns_422(client: TestClient) -> None:
    response = client.post(f"{API}/books", json={"title": "No author"})
    assert response.status_code == 422


def test_unknown_author_returns_422(client: TestClient) -> None:
    response = client.post(f"{API}/books", json=book_payload(999))
    assert response.status_code == 422


def test_get_book_and_404(client: TestClient) -> None:
    author_id = make_author(client)
    created = client.post(f"{API}/books", json=book_payload(author_id)).json()
    assert client.get(f"{API}/books/{created['id']}").json() == created
    assert client.get(f"{API}/books/999").status_code == 404
    assert client.get(f"{API}/books/0").status_code == 422  # id >= 1


def test_patch_changes_only_given_fields(client: TestClient) -> None:
    author_id = make_author(client)
    created = client.post(f"{API}/books", json=book_payload(author_id, description="Text")).json()
    response = client.patch(f"{API}/books/{created['id']}", json={"available": False})
    assert response.status_code == 200
    body = response.json()
    assert body["available"] is False
    assert body["title"] == "Dune" and body["description"] == "Text"


def test_patch_validation_and_conflicts(client: TestClient) -> None:
    author_id = make_author(client)
    first = client.post(f"{API}/books", json=book_payload(author_id)).json()
    second = client.post(f"{API}/books", json=book_payload(author_id, title="Hobbit", isbn=ISBN_B)).json()
    assert client.patch(f"{API}/books/{first['id']}", json={"year": 1}).status_code == 422
    assert client.patch(f"{API}/books/{first['id']}", json={"title": None}).status_code == 422
    assert client.patch(f"{API}/books/{first['id']}", json={"isbn": ISBN_B}).status_code == 409
    assert client.patch(f"{API}/books/{second['id']}", json={"isbn": ISBN_B}).status_code == 200  # свой ISBN
    assert client.patch(f"{API}/books/{first['id']}", json={"author_id": 999}).status_code == 422
    assert client.patch(f"{API}/books/999", json={"year": 2000}).status_code == 404


def test_delete_book_returns_204_without_body(client: TestClient) -> None:
    author_id = make_author(client)
    created = client.post(f"{API}/books", json=book_payload(author_id)).json()
    response = client.delete(f"{API}/books/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.delete(f"{API}/books/{created['id']}").status_code == 404


def test_list_envelope_pagination_filters_sort(client: TestClient) -> None:
    author_id = make_author(client)
    rows = [
        ("Zeta", "9780441013593", "scifi", 1990, True),
        ("Alpha", "9780547928227", "fantasy", 2000, False),
        ("Beta", "9780451524935", "scifi", 1980, True),
    ]
    for title, isbn, genre, year, available in rows:
        client.post(
            f"{API}/books",
            json=book_payload(author_id, title=title, isbn=isbn, genre=genre, year=year, available=available),
        )

    page = client.get(f"{API}/books", params={"size": 2}).json()
    assert set(page) == {"items", "total", "page", "size"}
    assert page["total"] == 3 and page["size"] == 2
    assert [b["title"] for b in page["items"]] == ["Alpha", "Beta"]
    assert [b["title"] for b in client.get(f"{API}/books", params={"size": 2, "page": 2}).json()["items"]] == ["Zeta"]

    assert client.get(f"{API}/books", params={"genre": "scifi"}).json()["total"] == 2
    assert client.get(f"{API}/books", params={"available_only": True}).json()["total"] == 2
    assert client.get(f"{API}/books", params={"q": "alp"}).json()["total"] == 1
    by_year = client.get(f"{API}/books", params={"sort": "-year"}).json()["items"]
    assert [b["year"] for b in by_year] == [2000, 1990, 1980]

    assert client.get(f"{API}/books", params={"size": 0}).status_code == 422
    assert client.get(f"{API}/books", params={"page": 0}).status_code == 422
    assert client.get(f"{API}/books", params={"sort": "price"}).status_code == 422


def test_authors_crud_and_nested_books(client: TestClient) -> None:
    author_id = make_author(client)
    other_id = make_author(client, "Stanisław Lem")
    client.post(f"{API}/books", json=book_payload(author_id))

    assert client.get(f"{API}/authors/{author_id}").json()["name"] == "Frank Herbert"
    assert client.get(f"{API}/authors/999").status_code == 404
    assert client.post(f"{API}/authors", json={"name": "R2D2"}).status_code == 422  # цифры в имени

    nested = client.get(f"{API}/authors/{author_id}/books").json()
    assert nested["total"] == 1 and nested["items"][0]["title"] == "Dune"
    assert client.get(f"{API}/authors/{other_id}/books").json()["total"] == 0
    assert client.get(f"{API}/authors/999/books").status_code == 404

    patched = client.patch(f"{API}/authors/{author_id}", json={"country": "Canada"}).json()
    assert patched["country"] == "Canada" and patched["name"] == "Frank Herbert"
    assert client.patch(f"{API}/authors/{author_id}", json={"name": None}).status_code == 422
    assert client.patch(f"{API}/authors/999", json={"country": "X"}).status_code == 404

    assert client.get(f"{API}/authors", params={"q": "lem"}).json()["total"] == 1


def test_delete_author_with_books_returns_409(client: TestClient) -> None:
    author_id = make_author(client)
    book = client.post(f"{API}/books", json=book_payload(author_id)).json()
    assert client.delete(f"{API}/authors/{author_id}").status_code == 409
    client.delete(f"{API}/books/{book['id']}")
    assert client.delete(f"{API}/authors/{author_id}").status_code == 204
    assert client.delete(f"{API}/authors/{author_id}").status_code == 404


def test_middleware_adds_timing_header(client: TestClient) -> None:
    assert "x-process-time-ms" in client.get("/health").headers


def test_no_verbs_in_paths() -> None:
    verbs = ("get", "create", "delete", "update", "add", "remove", "list")
    for path in app.openapi()["paths"]:
        segments = [s for s in path.split("/") if s and not s.startswith("{")]
        assert not any(s.lower().startswith(verbs) for s in segments), path
