# База данных BookNest (Лаб. 8, часть A)

PostgreSQL 17. Схема, тестовые данные, 12 запросов, проверка ограничений и эксперимент с индексами. ORM и миграции появятся в части B.

## ER-диаграмма

```mermaid
erDiagram
    authors ||--o{ books : "пишет (1:N)"
    books ||--o{ book_genres : "жанры (M:N)"
    genres ||--o{ book_genres : "книги (M:N)"
    users ||--|| profiles : "профиль (1:1)"
    users ||--o{ loans : "берёт (1:N)"
    books ||--o{ loans : "выдаётся (1:N)"

    authors { int id PK
        varchar name
        varchar country
        smallint birth_year }
    books { int id PK
        varchar title
        char isbn UK
        int author_id FK
        smallint publication_year
        text description
        smallint total_copies }
    genres { int id PK
        varchar code UK
        varchar name UK }
    book_genres { int book_id PK,FK
        int genre_id PK,FK }
    users { int id PK
        varchar email UK
        varchar password_hash
        varchar role
        timestamptz created_at }
    profiles { int user_id PK,FK
        varchar full_name
        varchar phone
        date birth_date }
    loans { int id PK
        int user_id FK
        int book_id FK
        date loaned_at
        date due_at
        date returned_at }
```

## Таблицы и связи

| Таблица | Назначение | Связи |
|---|---|---|
| `authors` | авторы | 1:N с `books` |
| `books` | книги, `total_copies` — число экземпляров | N:1 с `authors`, M:N с `genres`, 1:N с `loans` |
| `genres` | справочник жанров | M:N с `books` |
| `book_genres` | таблица-связка, составной ключ `(book_id, genre_id)` | M:N между книгами и жанрами |
| `users` | пользователи, роль, хэш пароля | 1:1 с `profiles`, 1:N с `loans` |
| `profiles` | ФИО, телефон, дата рождения | 1:1: первичный ключ `user_id` одновременно внешний |
| `loans` | выдачи: когда взята, срок, когда возвращена | N:1 с `users` и `books` |

**Нормализация (3НФ).** Нет полей со списками значений (жанры вынесены в `genres` и `book_genres`). Нет дублирования: имя автора хранится только в `authors`. Число свободных экземпляров нигде не хранится, а вычисляется: `total_copies` минус число невозвращённых выдач (`returned_at IS NULL`).

## Ограничения целостности

В схеме 23 ограничения кроме первичных ключей: 13 `CHECK`, 6 внешних ключей, 4 `UNIQUE`. Примеры: формат ISBN (13 цифр), диапазон года, `total_copies >= 1`, формат e-mail, допустимые роли, срок возврата позже даты выдачи.

## Выбор ON DELETE

| Внешний ключ | Поведение | Почему |
|---|---|---|
| `books.author_id` | `RESTRICT` | Нельзя удалить автора с книгами. Согласуется с кодом 409 в API из ЛР 7. |
| `book_genres.book_id` | `CASCADE` | Связка без книги бессмысленна, удаляется вместе с ней. |
| `book_genres.genre_id` | `RESTRICT` | Нельзя удалить жанр, который используется. |
| `profiles.user_id` | `CASCADE` | Профиль принадлежит пользователю. |
| `loans.user_id` | `RESTRICT` | История выдач не должна пропадать вместе с пользователем. |
| `loans.book_id` | `RESTRICT` | То же для книги. |

## Порядок запуска (Windows PowerShell, из корня проекта)

Один раз в каждом новом окне PowerShell:

```
$env:Path += ";C:\Program Files\PostgreSQL\17\bin"
$env:PGPASSWORD = "ваш_пароль_postgres"
$env:PGCLIENTENCODING = "UTF8"
```

Создание базы (кодировка UTF8 нужна для символов вроде «ł»):

```
psql -U postgres -h localhost -c "CREATE DATABASE booknest ENCODING 'UTF8' LOCALE_PROVIDER icu ICU_LOCALE 'ru-RU' LC_COLLATE 'C' LC_CTYPE 'C' TEMPLATE template0"
```

Если эта команда выдала ошибку про ICU, используйте вариант без него:

```
psql -U postgres -h localhost -c "CREATE DATABASE booknest ENCODING 'UTF8' LOCALE 'C' TEMPLATE template0"
```

Схема, данные и запросы:

```
psql -U postgres -h localhost -d booknest -f db/schema.sql
psql -U postgres -h localhost -d booknest -f db/seed.sql
psql -U postgres -h localhost -d booknest -f db/queries.sql
```

Проверка ограничений (каждая команда должна выдать ошибку):

```
psql -U postgres -h localhost -d booknest -f db/bad_inserts.sql
```

Эксперимент с индексами:

```
psql -U postgres -h localhost -d booknest -f db/bulk_data.sql
psql -U postgres -h localhost -d booknest -f db/explain.sql
psql -U postgres -h localhost -d booknest -f db/bulk_cleanup.sql
```

Чтобы пересоздать всё с нуля, повторите `schema.sql` и `seed.sql`: схема сама удаляет старые таблицы.

## Индексы и планы EXPLAIN ANALYZE

PostgreSQL не создаёт индексы на внешние ключи автоматически, а значения в `loans` по `user_id` и невозвращённые выдачи ищутся часто.

| Индекс | Запрос | Обоснование |
|---|---|---|
| `idx_loans_user_id ON loans (user_id)` | история выдач одного читателя | без индекса таблица читается целиком (Seq Scan) |
| `idx_loans_overdue ON loans (due_at) WHERE returned_at IS NULL` | просроченные выдачи | частичный индекс содержит около 1% строк, поэтому маленький и быстрый |

Результаты на 300 000 выдач (неделя 10, PostgreSQL 17.12):

| Запрос | До | После |
|---|---|---|
| A: история читателя | 285,600 мс, Parallel Seq Scan | 0,428 мс, Bitmap Index Scan |
| B: просрочки | 355,304 мс, Parallel Seq Scan | 0,295 мс, Index Scan |

Третий индекс `idx_loans_active_book ON loans (book_id) WHERE returned_at IS NULL` добавлен миграцией 0003: каталог считает по нему выданные экземпляры.

## Файлы

| Файл | Назначение |
|---|---|
| `schema.sql` | DDL: 7 таблиц и ограничения |
| `seed.sql` | 5 авторов, 5 жанров, 30 книг, 10 пользователей, 20 выдач (5 просрочены, 11 возвращены) |
| `queries.sql` | 12 запросов |
| `bad_inserts.sql` | три некорректные вставки и запрещённое удаление |
| `bulk_data.sql`, `bulk_cleanup.sql` | большой набор данных для индексов и его удаление |
| `explain.sql` | индексы и планы до и после |
