# BookNest

Веб-приложение книжного клуба университета: читатели ищут книги и берут их на срок, библиотекарь ведёт каталог и видит все выдачи. Учебный проект по дисциплине «Современные веб-технологии».

## Стек

- Клиент: HTML, CSS, JavaScript (ES-модули), Vite, Vitest, Testing Library
- Сервер: Python, FastAPI, SQLAlchemy 2.0, Alembic, pytest
- База данных: PostgreSQL

## Схема БД

Семь таблиц: `authors`, `books`, `genres`, `book_genres`, `users`, `profiles`, `loans`. ER-диаграмма и описание ограничений: `db/README.md`. Структура меняется только миграциями (`backend/migrations`).

## Запуск

Нужны Python 3.12+, Node.js 22+ и PostgreSQL. Открывается два окна терминала.

1. Сервер: выполните шаги из `backend/README.md` (базы, `.env`, миграции, данные). Он запускается на http://localhost:8001.
2. Клиент, из корня проекта:

```
npm install
npm run dev
```

Откройте http://localhost:5173. Запросы `/api` Vite передаёт серверу, поэтому CORS в разработке не нужен.

## Переменные окружения

| Переменная | Файл | Назначение |
|---|---|---|
| `DATABASE_URL` | `backend/.env` | адрес рабочей базы, обязательна |
| `TEST_DATABASE_URL` | `backend/.env` | адрес тестовой базы, имя должно оканчиваться на `_test` |
| `SECRET_KEY` | `backend/.env` | ключ подписи JWT, обязателен, от 32 символов |
| `ACCESS_TTL_MIN`, `REFRESH_TTL_DAYS` | `backend/.env` | срок жизни токенов |
| `CORS_ORIGINS`, `LOG_LEVEL` | `backend/.env` | разрешённые источники и уровень журнала |
| `DEMO_PASSWORD` | `backend/.env` | пароль демо-пользователей |
| `API_TARGET`, `WEB_PORT` | `.env` | куда передавать `/api` и порт клиента (есть значения по умолчанию) |
| `VITE_API_BASE_URL` | `.env` | базовый адрес API в браузере, не секрет |

## Тесты

```
npm test                  # клиент
cd backend; pytest -q     # сервер, на отдельной базе booknest_test
```

## Документы

`docs/api-design.md` — API, `docs/permissions.md` — права доступа, `docs/security-review.md` — аудит безопасности, `docs/code-review.md` — ревью.

## Лабораторные работы

| Работа | Ветка | Содержание |
|---|---|---|
| Практика 1 | `feature/week1-report` | Жизненный цикл HTTP-запроса |
| Лаб. 1 | `lab-1/markup` | Семантический HTML |
| Лаб. 2 | `lab-2/styles` | Адаптивная вёрстка, дизайн-токены, тёмная тема |
| Лаб. 3 | `lab-3/js-app` | Интерактивный каталог на JavaScript |
| Лаб. 4 | `lab-4/api` | Интеграция с Open Library API |
| Лаб. 7 | `lab-7/backend` | Backend на FastAPI |
| Лаб. 8A | `lab-8a/schema` | Схема PostgreSQL, запросы и индексы |
| Лаб. 9 | `lab-9/auth` | Аутентификация JWT, роли, выдачи, аудит безопасности |
| Лаб. 10 | `lab-10/integration` | Клиент на собственном API, единый формат ошибок, тесты |
| Неделя 15 | `week-15/review` | Code review, индекс активных выдач, исправления |

## Использование AI

При разработке использовался AI-ассистент Claude (Anthropic).
