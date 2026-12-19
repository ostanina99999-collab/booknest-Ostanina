"""Общие фикстуры. Тесты работают только на отдельной базе *_test, рабочая база не затрагивается."""

import os
from collections.abc import Callable, Iterator

import pytest
from alembic import command
from alembic.config import Config
from dotenv import load_dotenv
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, select
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

load_dotenv()
TEST_URL = os.environ["TEST_DATABASE_URL"]
if not (make_url(TEST_URL).database or "").endswith("_test"):
    raise RuntimeError("TEST_DATABASE_URL должен указывать на базу с именем *_test")

from app.core.rate_limit import login_limiter  # noqa: E402
from app.core.security import create_access_token, hash_password  # noqa: E402
from app.db import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Author, Book, Genre, Profile, User  # noqa: E402

PASSWORD = "Kniga2026"
PASSWORD_HASH = hash_password(PASSWORD)  # bcrypt медленный: считаем один раз на весь запуск

Headers = dict[str, str]


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    """Схема тестовой базы строится теми же миграциями, что и рабочая."""
    config = Config("alembic.ini")
    config.attributes["url"] = TEST_URL
    command.downgrade(config, "base")
    command.upgrade(config, "head")
    test_engine = create_engine(TEST_URL)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    """Каждый тест живёт в своей транзакции, которая в конце откатывается.

    commit() внутри приложения закрывает только SAVEPOINT, поэтому в базе ничего не остаётся.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(connection, join_transaction_mode="create_savepoint", expire_on_commit=False)
    session.add_all(Genre(code=c, name=c.title()) for c in ("novel", "romance", "fantasy", "detective", "scifi"))
    session.commit()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    login_limiter.reset()
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture
def make_user(db: Session) -> Callable[..., User]:
    def factory(email: str, role: str = "reader", is_active: bool = True) -> User:
        user = User(email=email, password_hash=PASSWORD_HASH, role=role, is_active=is_active)
        user.profile = Profile(full_name="Test User")
        db.add(user)
        db.commit()
        return user

    return factory


def bearer(user: User) -> Headers:
    return {"Authorization": f"Bearer {create_access_token(user.id, user.role)}"}


@pytest.fixture
def reader(make_user: Callable[..., User]) -> User:
    return make_user("reader@booknest.test")


@pytest.fixture
def reader_auth(reader: User) -> Headers:
    return bearer(reader)


@pytest.fixture
def librarian_auth(make_user: Callable[..., User]) -> Headers:
    return bearer(make_user("librarian@booknest.test", "librarian"))


@pytest.fixture
def author(db: Session) -> Author:
    item = Author(name="Frank Herbert", country="USA")
    db.add(item)
    db.commit()
    return item


@pytest.fixture
def book(db: Session, author: Author) -> Book:
    """Книга с единственным экземпляром."""
    item = Book(title="Dune", isbn="9780441013593", author_id=author.id, year=1965, total_copies=1)
    item.genre_links = [db.scalars(select(Genre).where(Genre.code == "scifi")).one()]
    db.add(item)
    db.commit()
    return item
