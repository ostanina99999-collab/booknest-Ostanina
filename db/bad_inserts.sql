-- BookNest: три заведомо некорректные вставки и одно запрещённое удаление
-- Каждая команда должна завершиться ОШИБКОЙ: так проверяется работа ограничений.
-- Запуск: psql -U postgres -h localhost -d booknest -f db/bad_inserts.sql
SET client_encoding = 'UTF8';

\echo '--- 1. CHECK: ISBN is not 13 digits ---'
INSERT INTO books (title, isbn, author_id, publication_year) VALUES ('Bad book', 'abc', 1, 2000);

\echo '--- 2. FOREIGN KEY: loan of a non-existent book ---'
INSERT INTO loans (user_id, book_id, loaned_at, due_at) VALUES (3, 9999, current_date, current_date + 14);

\echo '--- 3. UNIQUE: book with an already existing ISBN ---'
INSERT INTO books (title, isbn, author_id, publication_year) VALUES ('Dune copy', '9781000000016', 1, 2000);

\echo '--- 4. ON DELETE RESTRICT: deleting an author who has books ---'
DELETE FROM authors WHERE id = 1;
