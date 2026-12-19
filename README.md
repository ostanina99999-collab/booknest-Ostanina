# BookNest

Учебный проект по дисциплине «Современные веб-технологии». Каталог книг для книжного клуба университета.

## Лабораторные работы

| Работа | Ветка | Содержание |
|---|---|---|
| Практика 1 | `feature/week1-report` | Жизненный цикл HTTP-запроса |
| Лаб. 1 | `lab-1/markup` | Семантический HTML |
| Лаб. 2 | `lab-2/styles` | Адаптивная вёрстка, дизайн-токены, тёмная тема |
| Лаб. 3 | `lab-3/js-app` | Интерактивный каталог на JavaScript |
| Лаб. 4 | `lab-4/api` | Интеграция с Open Library API |
| Лаб. 7 | `lab-7/api` | Backend на FastAPI: REST API книг и авторов (папка `backend/`) |
| Лаб. 8A | `lab-8a/schema` | Схема PostgreSQL, запросы и индексы (папка `db/`) |
| Лаб. 9 | `lab-9/auth` | Аутентификация JWT, роли, выдачи, аудит безопасности |

## Запуск

Модули ES не работают с `file://`, нужен локальный сервер. Из корня проекта:

```
python -m http.server 8000
```

Откройте http://localhost:8000/index.html

## Проверка логики без браузера

```
node check.mjs
```

Сеть в проверках подменена, интернет не нужен.

## Backend и база данных

Запуск сервера, миграции и тесты: `backend/README.md`. Спецификация API: `docs/api-design.md`, права доступа: `docs/permissions.md`, аудит безопасности: `docs/security-review.md`. SQL-скрипты ЛР 8A: `db/README.md`.

## Лаб. 4: структура

```
js/
  api/client.js     единственное место с fetch, класс ApiError, проверка response.ok
  api/books.js      searchBooks(), getBook() (Promise.all для независимых запросов)
  lib/books.js      чистые функции: сборка запроса, пагинация, состояния, список желаемого
  lib/errors.js     тексты ошибок по типу сбоя (сеть / 4xx / 5xx / не JSON)
  lib/debounce.js   debounce 350 мс
  ui/render.js      единственное место, которое меняет страницу
  main.js           состояние, AbortController, события
  book-page.js      страница деталей книги
docs/lab4/api-collection.json   коллекция запросов для Thunder Client
```

## Четыре состояния каталога

На экране всегда ровно одно: `loading`, `success`, `empty`, `error`.
Состояние вычисляется функцией `getViewState()` и применяется в одном месте (`showPanel()` в `ui/render.js`).

## Источник данных

[Open Library API](https://openlibrary.org/developers/api): поиск `/search.json`, книга `/works/{id}.json`.
