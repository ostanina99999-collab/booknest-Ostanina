"""Исходная схема: семь таблиц из db/schema.sql (Лаб. 8A) и два индекса."""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

SCHEMA = r"""
-- ---------- Авторы ----------
CREATE TABLE authors (
    id          integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        varchar(100) NOT NULL,
    country     varchar(60),
    birth_year  smallint,
    CONSTRAINT authors_name_not_blank CHECK (length(trim(name)) >= 2),
    CONSTRAINT authors_birth_year_range CHECK (birth_year BETWEEN 1000 AND 2100)
);

-- ---------- Жанры (справочник) ----------
CREATE TABLE genres (
    id    integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code  varchar(30) NOT NULL,
    name  varchar(60) NOT NULL,
    CONSTRAINT genres_code_unique UNIQUE (code),
    CONSTRAINT genres_name_unique UNIQUE (name),
    CONSTRAINT genres_code_format CHECK (code ~ '^[a-z]+$')
);

-- ---------- Книги (связь 1:N с авторами) ----------
CREATE TABLE books (
    id                integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title             varchar(200) NOT NULL,
    isbn              char(13) NOT NULL,
    author_id         integer NOT NULL,
    publication_year  smallint NOT NULL,
    description       text,
    total_copies      smallint NOT NULL DEFAULT 1,
    CONSTRAINT books_title_not_blank CHECK (length(trim(title)) >= 1),
    CONSTRAINT books_isbn_unique UNIQUE (isbn),
    CONSTRAINT books_isbn_format CHECK (isbn ~ '^[0-9]{13}$'),
    CONSTRAINT books_year_range CHECK (publication_year BETWEEN 1450 AND 2100),
    CONSTRAINT books_copies_positive CHECK (total_copies >= 1),
    -- нельзя удалить автора, пока у него есть книги (согласуется с кодом 409 в API из ЛР 7)
    CONSTRAINT books_author_fk FOREIGN KEY (author_id) REFERENCES authors (id) ON DELETE RESTRICT
);

-- ---------- Книги <-> жанры (связь M:N, составной первичный ключ) ----------
CREATE TABLE book_genres (
    book_id   integer NOT NULL,
    genre_id  integer NOT NULL,
    PRIMARY KEY (book_id, genre_id),
    -- связка не имеет смысла без книги: удаляется вместе с ней
    CONSTRAINT book_genres_book_fk FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE CASCADE,
    -- жанр, который используется, удалять нельзя
    CONSTRAINT book_genres_genre_fk FOREIGN KEY (genre_id) REFERENCES genres (id) ON DELETE RESTRICT
);

-- ---------- Пользователи ----------
CREATE TABLE users (
    id             integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email          varchar(254) NOT NULL,
    password_hash  varchar(255) NOT NULL,
    role           varchar(10) NOT NULL DEFAULT 'reader',
    created_at     timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT users_email_unique UNIQUE (email),
    CONSTRAINT users_email_format CHECK (email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
    CONSTRAINT users_role_allowed CHECK (role IN ('reader', 'librarian', 'admin'))
);

-- ---------- Профили (связь 1:1: первичный ключ совпадает с внешним) ----------
CREATE TABLE profiles (
    user_id     integer PRIMARY KEY,
    full_name   varchar(100) NOT NULL,
    phone       varchar(20),
    birth_date  date,
    CONSTRAINT profiles_name_not_blank CHECK (length(trim(full_name)) >= 2),
    CONSTRAINT profiles_birth_date_range CHECK (birth_date > DATE '1900-01-01'),
    -- профиль принадлежит пользователю: удаляется вместе с ним
    CONSTRAINT profiles_user_fk FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
);

-- ---------- Выдачи (связь N:1 с пользователями и книгами) ----------
CREATE TABLE loans (
    id           integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id      integer NOT NULL,
    book_id      integer NOT NULL,
    loaned_at    date NOT NULL DEFAULT current_date,
    due_at       date NOT NULL,
    returned_at  date,
    CONSTRAINT loans_due_after_loaned CHECK (due_at > loaned_at),
    CONSTRAINT loans_returned_after_loaned CHECK (returned_at IS NULL OR returned_at >= loaned_at),
    -- история выдач не должна пропадать: пользователя и книгу с выдачами удалить нельзя
    CONSTRAINT loans_user_fk FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT loans_book_fk FOREIGN KEY (book_id) REFERENCES books (id) ON DELETE RESTRICT
);

CREATE INDEX idx_loans_user_id ON loans (user_id);
CREATE INDEX idx_loans_overdue ON loans (due_at) WHERE returned_at IS NULL;
"""


def upgrade() -> None:
    op.get_bind().exec_driver_sql(SCHEMA)


def downgrade() -> None:
    op.execute("DROP TABLE loans, book_genres, profiles, books, genres, users, authors")
