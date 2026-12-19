"""Регистрация, вход, токены и ограничение попыток."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from jose import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import create_access_token
from app.models import User
from tests.conftest import PASSWORD

AUTH = "/api/v1/auth"
NEW_USER = {"email": "New@Booknest.test", "password": PASSWORD, "full_name": "Айша Серикова"}


def login(client: TestClient, email: str, password: str = PASSWORD) -> dict[str, str]:
    response = client.post(f"{AUTH}/token", data={"username": email, "password": password})
    assert response.status_code == 200
    return response.json()


def test_register_returns_201_without_hash(client: TestClient, db: Session) -> None:
    response = client.post(f"{AUTH}/register", json={**NEW_USER, "role": "admin"})
    assert response.status_code == 201
    assert set(response.json()) == {"id", "email", "role"}
    assert response.json()["role"] == "reader"  # роль из запроса игнорируется
    stored = db.scalars(select(User).where(User.email == "new@booknest.test")).one()
    assert stored.password_hash.startswith("$2b$") and PASSWORD not in stored.password_hash


def test_register_taken_email_returns_409(client: TestClient) -> None:
    client.post(f"{AUTH}/register", json=NEW_USER)
    assert client.post(f"{AUTH}/register", json=NEW_USER).status_code == 409


@pytest.mark.parametrize("password", ["short1", "onlyletters", "1234567890"])
def test_weak_password_returns_422(client: TestClient, password: str) -> None:
    assert client.post(f"{AUTH}/register", json={**NEW_USER, "password": password}).status_code == 422


def test_login_and_me(client: TestClient, reader: User) -> None:
    tokens = login(client, reader.email)
    response = client.get(f"{AUTH}/me", headers={"Authorization": f"Bearer {tokens['access_token']}"})
    assert response.json() == {"id": reader.id, "email": reader.email, "role": "reader"}


def test_failed_login_message_is_the_same(client: TestClient, reader: User, make_user: Callable[..., User]) -> None:
    blocked = make_user("blocked@booknest.test", is_active=False)
    answers = [
        client.post(f"{AUTH}/token", data={"username": reader.email, "password": "Wrong1234"}),
        client.post(f"{AUTH}/token", data={"username": "nobody@booknest.test", "password": PASSWORD}),
        client.post(f"{AUTH}/token", data={"username": blocked.email, "password": PASSWORD}),
    ]
    assert [a.status_code for a in answers] == [401, 401, 401]
    assert len({message(a.json()) for a in answers}) == 1


def message(body: dict[str, str]) -> str:
    return body["message"]


def test_sixth_failed_login_returns_429(client: TestClient, reader: User) -> None:
    codes = [
        client.post(f"{AUTH}/token", data={"username": reader.email, "password": "Wrong1234"}).status_code
        for _ in range(6)
    ]
    assert codes == [401] * 5 + [429]


def test_token_payload_has_only_allowed_claims(client: TestClient, reader: User) -> None:
    tokens = login(client, reader.email)
    access = jwt.get_unverified_claims(tokens["access_token"])
    assert set(access) == {"sub", "role", "type", "iat", "exp"}
    assert access["exp"] - access["iat"] == settings.access_ttl_min * 60


def test_forged_and_expired_tokens_return_401(client: TestClient, reader: User) -> None:
    claims = {"sub": str(reader.id), "role": "admin", "type": "access"}
    future, past = (datetime.now(UTC) + timedelta(minutes=m) for m in (5, -5))
    forged = jwt.encode({**claims, "exp": future}, "x" * 32, "HS256")
    expired = jwt.encode({**claims, "exp": past}, settings.secret_key, "HS256")
    for token in (forged, expired, "garbage"):
        assert client.get(f"{AUTH}/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_refresh_gives_new_access_token(client: TestClient, reader: User) -> None:
    tokens = login(client, reader.email)
    response = client.post(f"{AUTH}/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert response.status_code == 200
    fresh = response.json()["access_token"]
    assert client.get(f"{AUTH}/me", headers={"Authorization": f"Bearer {fresh}"}).status_code == 200


def test_token_types_are_not_interchangeable(client: TestClient, reader: User) -> None:
    tokens = login(client, reader.email)
    assert client.post(f"{AUTH}/refresh", json={"refresh_token": tokens["access_token"]}).status_code == 401
    headers = {"Authorization": f"Bearer {tokens['refresh_token']}"}
    assert client.get(f"{AUTH}/me", headers=headers).status_code == 401


def test_blocked_user_loses_access_immediately(client: TestClient, db: Session, reader: User) -> None:
    headers = {"Authorization": f"Bearer {create_access_token(reader.id, reader.role)}"}
    reader.is_active = False
    db.commit()
    assert client.get(f"{AUTH}/me", headers=headers).status_code == 401
