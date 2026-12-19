# BookNest API

REST API на FastAPI и PostgreSQL: книги, авторы, пользователи, выдачи.

## Запуск (Windows PowerShell, из папки `backend`)

1. Создайте пользователя и две базы (команды выполняются от имени postgres):

```
psql -U postgres -h localhost -c "CREATE ROLE booknest LOGIN PASSWORD 'changeme'"
psql -U postgres -h localhost -c "CREATE DATABASE booknest OWNER booknest ENCODING 'UTF8' LOCALE 'C' TEMPLATE template0"
psql -U postgres -h localhost -c "CREATE DATABASE booknest_test OWNER booknest ENCODING 'UTF8' LOCALE 'C' TEMPLATE template0"
```

   Если база `booknest` уже есть с ЛР 8A, удалите её перед этим: `psql -U postgres -h localhost -c "DROP DATABASE booknest"`. Тестовые данные загрузятся заново на шаге 3.

2. Установите зависимости и создайте `.env`:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
copy .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

   Вставьте полученную строку в `SECRET_KEY`, придумайте `DEMO_PASSWORD`.

3. Примените миграции, загрузите данные и задайте пароли демо-пользователям:

```
alembic upgrade head
$env:PGCLIENTENCODING = "UTF8"
psql -U booknest -h localhost -d booknest -f ../db/seed.sql
python scripts/set_demo_passwords.py
uvicorn app.main:app --port 8001
```

Swagger UI: http://localhost:8001/docs. Демо-пользователи: `reader1@booknest.test`, `librarian@booknest.test`.

## Проверки

```
pytest -q
ruff check .
```

Тесты работают на базе `booknest_test` и ничего в ней не оставляют.
