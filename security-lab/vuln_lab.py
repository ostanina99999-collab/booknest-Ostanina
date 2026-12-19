"""Учебный уязвимый стенд (практика 12). ТОЛЬКО для локального запуска, в проект не подключается.

У каждой уязвимости есть пара: /bad/... (дефект) и /good/... (исправление).
Запуск: uvicorn vuln_lab:app --host 127.0.0.1 --port 8099
"""

import sqlite3

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import HTMLResponse

app = FastAPI()
db = sqlite3.connect(":memory:", check_same_thread=False)
db.executescript("""
CREATE TABLE books (id INTEGER, title TEXT, hidden INTEGER);
INSERT INTO books VALUES (1, 'Dune', 0), (2, 'Solaris', 0), (3, 'Draft: secret book', 1);
""")
LOANS = {1: {"user": "anna", "book": "Dune"}, 2: {"user": "boris", "book": "Solaris"}}


@app.get("/bad/books")
def bad_search(q: str) -> list[str]:
    sql = f"SELECT title FROM books WHERE hidden = 0 AND title LIKE '%{q}%'"  # строка склеена с вводом
    return [row[0] for row in db.execute(sql)]


@app.get("/good/books")
def good_search(q: str) -> list[str]:
    sql = "SELECT title FROM books WHERE hidden = 0 AND title LIKE ?"
    return [row[0] for row in db.execute(sql, (f"%{q}%",))]


@app.get("/bad/loans/{loan_id}")
def bad_loan(loan_id: int, x_user: str = Header()) -> dict[str, str]:
    return LOANS[loan_id]  # вошёл ли пользователь — известно, его ли это выдача — не проверяется


@app.get("/good/loans/{loan_id}")
def good_loan(loan_id: int, x_user: str = Header()) -> dict[str, str]:
    loan = LOANS.get(loan_id)
    if loan is None or loan["user"] != x_user:
        raise HTTPException(404, "Выдача не найдена")
    return loan


PAGE = """<!doctype html><meta charset=utf-8><title>Отзывы</title><h1>Отзыв</h1><p id=review></p>
<script>const text = new URLSearchParams(location.search).get('text');
document.querySelector('#review').%s = text;</script>"""


@app.get("/bad/review", response_class=HTMLResponse)
def bad_review() -> str:
    return PAGE % "innerHTML"


@app.get("/good/review", response_class=HTMLResponse)
def good_review() -> str:
    return PAGE % "textContent"
