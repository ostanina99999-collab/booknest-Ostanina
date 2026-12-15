-- BookNest: удаляет данные эксперимента с индексами (всё, что добавил db/bulk_data.sql)
-- Запуск: psql -U postgres -h localhost -d booknest -f db/bulk_cleanup.sql
SET client_encoding = 'UTF8';
DELETE FROM loans WHERE user_id IN (SELECT id FROM users WHERE email LIKE 'bulk%@booknest.test');
DELETE FROM users WHERE email LIKE 'bulk%@booknest.test';
VACUUM ANALYZE loans;
SELECT (SELECT count(*) FROM users) AS users, (SELECT count(*) FROM loans) AS loans;
