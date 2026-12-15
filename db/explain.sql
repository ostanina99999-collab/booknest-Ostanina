-- BookNest: два индекса и планы EXPLAIN ANALYZE до и после (Лаб. 8, часть A)
-- Сначала выполните db/bulk_data.sql, затем:
-- psql -U postgres -h localhost -d booknest -f db/explain.sql
SET client_encoding = 'UTF8';
SET client_min_messages = warning;

-- Повторный запуск: убираем индексы, чтобы снова получить план «до»
DROP INDEX IF EXISTS idx_loans_user_id;
DROP INDEX IF EXISTS idx_loans_overdue;
ANALYZE loans;

-- Берём реального читателя из набора для эксперимента (его номер зависит от счётчика)
SELECT min(id) + 777 AS demo_user FROM users WHERE email LIKE 'bulk%@booknest.test' \gset

\echo ''
\echo '########## QUERY A: loan history of one reader ##########'
\echo '---------- BEFORE index ----------'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, book_id, loaned_at, due_at, returned_at
FROM loans
WHERE user_id = :demo_user
ORDER BY loaned_at DESC;

\echo ''
\echo '########## QUERY B: overdue loans ##########'
\echo '---------- BEFORE index ----------'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, user_id, book_id, due_at
FROM loans
WHERE returned_at IS NULL AND due_at < current_date
ORDER BY due_at
LIMIT 50;

-- Индекс 1: внешний ключ user_id. PostgreSQL не создаёт индексы на внешние ключи сам.
CREATE INDEX idx_loans_user_id ON loans (user_id);

-- Индекс 2: частичный. Содержит только невозвращённые выдачи (около 1% строк),
-- поэтому он маленький и ускоряет поиск просрочек.
CREATE INDEX idx_loans_overdue ON loans (due_at) WHERE returned_at IS NULL;

ANALYZE loans;

\echo ''
\echo '########## QUERY A ##########'
\echo '---------- AFTER index idx_loans_user_id ----------'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, book_id, loaned_at, due_at, returned_at
FROM loans
WHERE user_id = :demo_user
ORDER BY loaned_at DESC;

\echo ''
\echo '########## QUERY B ##########'
\echo '---------- AFTER index idx_loans_overdue ----------'
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, user_id, book_id, due_at
FROM loans
WHERE returned_at IS NULL AND due_at < current_date
ORDER BY due_at
LIMIT 50;
