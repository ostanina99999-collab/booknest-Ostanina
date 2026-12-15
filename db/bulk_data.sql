-- BookNest: большой набор данных ТОЛЬКО для эксперимента с индексами (Лаб. 8, часть A)
-- Добавляет 5000 читателей и 300000 выдач. Удаляется скриптом db/bulk_cleanup.sql
-- Можно запускать повторно: сначала удаляются данные прошлого запуска.
-- Запуск: psql -U postgres -h localhost -d booknest -f db/bulk_data.sql
\set ON_ERROR_STOP on
SET client_encoding = 'UTF8';

-- Удаляем остатки прошлого запуска (если они есть)
DELETE FROM loans WHERE user_id IN (SELECT id FROM users WHERE email LIKE 'bulk%@booknest.test');
DELETE FROM users WHERE email LIKE 'bulk%@booknest.test';

INSERT INTO users (email, password_hash, role)
SELECT 'bulk' || n || '@booknest.test', 'demo-hash-not-for-login', 'reader'
FROM generate_series(1, 5000) AS n;

-- 300000 выдач за последние 2 года; около 1% остаётся невозвращённым (это просроченные выдачи).
-- Номера читателей берутся из реально созданных пользователей (их номера зависят от счётчика).
WITH bulk_users AS (
    SELECT array_agg(id ORDER BY id) AS ids
    FROM users
    WHERE email LIKE 'bulk%@booknest.test'
)
INSERT INTO loans (user_id, book_id, loaned_at, due_at, returned_at)
SELECT user_id,
       book_id,
       loaned_at,
       loaned_at + 14,
       CASE WHEN random() < 0.01 THEN NULL ELSE loaned_at + (1 + floor(random() * 14))::int END
FROM (
    SELECT bu.ids[1 + floor(random() * cardinality(bu.ids))::int] AS user_id,
           1 + floor(random() * 30)::int AS book_id,
           current_date - (30 + floor(random() * 700))::int AS loaned_at
    FROM bulk_users bu, generate_series(1, 300000)
) src;

ANALYZE loans;
SELECT count(*) AS loans_total,
       count(*) FILTER (WHERE returned_at IS NULL) AS not_returned
FROM loans;
