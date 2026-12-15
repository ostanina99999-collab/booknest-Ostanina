-- BookNest: 12 SQL-запросов (Лаб. 8, часть A)
-- Запуск: psql -U postgres -h localhost -d booknest -f db/queries.sql
SET client_encoding = 'UTF8';

\echo '=== 1. Catalog with aggregates: author, genres, available copies ==='
SELECT b.id,
       b.title,
       a.name AS author,
       string_agg(DISTINCT g.name, ', ' ORDER BY g.name) AS genres,
       b.total_copies,
       count(DISTINCT l.id) FILTER (WHERE l.returned_at IS NULL) AS on_loan,
       b.total_copies - count(DISTINCT l.id) FILTER (WHERE l.returned_at IS NULL) AS available
FROM books b
JOIN authors a ON a.id = b.author_id
LEFT JOIN book_genres bg ON bg.book_id = b.id
LEFT JOIN genres g ON g.id = bg.genre_id
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY b.id, a.name
ORDER BY b.title
LIMIT 10;

\echo '=== 2. Overdue loans: who, what and how many days ==='
SELECT l.id AS loan_id,
       p.full_name AS reader,
       b.title,
       l.due_at,
       current_date - l.due_at AS days_overdue
FROM loans l
JOIN users u ON u.id = l.user_id
JOIN profiles p ON p.user_id = u.id
JOIN books b ON b.id = l.book_id
WHERE l.returned_at IS NULL
  AND l.due_at < current_date
ORDER BY days_overdue DESC;

\echo '=== 3. Top 3 authors by number of loans ==='
SELECT a.name, count(l.id) AS loans_count
FROM authors a
JOIN books b ON b.author_id = a.id
JOIN loans l ON l.book_id = b.id
GROUP BY a.id
ORDER BY loans_count DESC, a.name
LIMIT 3;

\echo '=== 4. Users with no loans at all ==='
SELECT u.id, u.email, p.full_name
FROM users u
JOIN profiles p ON p.user_id = u.id
WHERE NOT EXISTS (SELECT 1 FROM loans l WHERE l.user_id = u.id)
ORDER BY u.id;

\echo '=== 5. Genre statistics: books and loans ==='
SELECT g.name AS genre,
       count(DISTINCT bg.book_id) AS books,
       count(l.id) AS loans
FROM genres g
LEFT JOIN book_genres bg ON bg.genre_id = g.id
LEFT JOIN loans l ON l.book_id = bg.book_id
GROUP BY g.id
ORDER BY loans DESC, g.name;

\echo '=== 6. Catalog pagination: page 2, 10 books per page ==='
SELECT b.id, b.title, a.name AS author
FROM books b
JOIN authors a ON a.id = b.author_id
ORDER BY b.title, b.id
LIMIT 10 OFFSET 10;

\echo '=== 7. Books available right now ==='
SELECT b.title,
       b.total_copies - count(l.id) FILTER (WHERE l.returned_at IS NULL) AS available
FROM books b
LEFT JOIN loans l ON l.book_id = b.id
GROUP BY b.id
HAVING b.total_copies - count(l.id) FILTER (WHERE l.returned_at IS NULL) > 0
ORDER BY available DESC, b.title
LIMIT 10;

\echo '=== 8. Books ranked by loans (window function RANK) ==='
SELECT title, loans_count, rank() OVER (ORDER BY loans_count DESC) AS place
FROM (
    SELECT b.title, count(l.id) AS loans_count
    FROM books b
    JOIN loans l ON l.book_id = b.id
    GROUP BY b.id
) t
ORDER BY place, title
LIMIT 5;

\echo '=== 9. Average reading time (days) per author, returned loans only ==='
SELECT a.name,
       round(avg(l.returned_at - l.loaned_at), 1) AS avg_days,
       count(*) AS returned_loans
FROM loans l
JOIN books b ON b.id = l.book_id
JOIN authors a ON a.id = b.author_id
WHERE l.returned_at IS NOT NULL
GROUP BY a.id
ORDER BY avg_days DESC;

\echo '=== 10. Readers with several unreturned books ==='
SELECT p.full_name, count(*) AS active_loans
FROM loans l
JOIN profiles p ON p.user_id = l.user_id
WHERE l.returned_at IS NULL
GROUP BY p.user_id
HAVING count(*) > 1
ORDER BY active_loans DESC, p.full_name;

\echo '=== 11. Case-insensitive title search (substring "dune") ==='
SELECT b.id, b.title, a.name AS author
FROM books b
JOIN authors a ON a.id = b.author_id
WHERE b.title ILIKE '%dune%'
ORDER BY b.publication_year;

\echo '=== 12. Loans per week over the last 90 days ==='
SELECT date_trunc('week', l.loaned_at)::date AS week_start,
       count(*) AS loans_count
FROM loans l
WHERE l.loaned_at >= current_date - 90
GROUP BY week_start
ORDER BY week_start;
