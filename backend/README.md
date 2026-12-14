# BookNest API (Лаб. 7)

REST API на FastAPI: книги и авторы, CRUD, фильтры, пагинация. Данные хранятся в памяти и пропадают при перезапуске.

## Запуск (Windows PowerShell)

Из папки `backend`:

```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8001
```

Если PowerShell запрещает запуск скриптов, выполните один раз: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

Порт 8001 выбран, чтобы не конфликтовать с фронтендом (`python -m http.server 8000`).

- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc
- Проверка: http://localhost:8001/health

При старте загружаются демо-данные (6 авторов, 9 книг). Отключить: переменная окружения `BOOKNEST_SEED=0`.

## Проверки

```
pytest            # 22 теста: коды 200, 201, 204, 404, 409, 422
ruff check .      # линтер, включая проверку аннотаций типов
ruff format --check .
python scripts/export_openapi.py   # обновить openapi.json
```

## Структура

```
app/
  main.py             сборка приложения (меньше 60 строк)
  config.py           настройки
  core/               пагинация (Pagination, Page[T]), middleware логирования, ошибки, зависимости
  schemas/            Create / Update / Read и собственные валидаторы
  repositories/       хранилища в памяти, демо-данные
  routers/            books, authors, health
tests/test_api.py
openapi.json          экспорт OpenAPI-схемы
```

Спецификация и принятые решения: `../docs/api-design.md`. Коллекция запросов для Thunder Client: `../docs/lab7/api-collection.json` (запросы 1–6 рассчитаны на только что запущенный сервер).
