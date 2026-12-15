-- BookNest: тестовые данные (Лаб. 8, часть A)
-- 5 авторов, 5 жанров, 30 книг, 10 пользователей (с профилями), 20 выдач.
-- Даты выдач считаются от текущей даты, поэтому просроченные выдачи остаются просроченными.
\set ON_ERROR_STOP on
SET client_encoding = 'UTF8';

TRUNCATE loans, book_genres, profiles, books, genres, users, authors RESTART IDENTITY CASCADE;

INSERT INTO authors (name, country, birth_year) VALUES
    ('Frank Herbert', 'USA', 1920),
    ('J. R. R. Tolkien', 'United Kingdom', 1892),
    ('Stanislaw Lem', 'Poland', 1921),
    ('Agatha Christie', 'United Kingdom', 1890),
    ('Jane Austen', 'United Kingdom', 1775);

INSERT INTO genres (code, name) VALUES
    ('novel', 'Novel'),
    ('romance', 'Romance'),
    ('fantasy', 'Fantasy'),
    ('detective', 'Detective'),
    ('scifi', 'Science fiction');

INSERT INTO books (title, isbn, author_id, publication_year, total_copies) VALUES
    ('Dune', '9781000000016', 1, 1965, 3),
    ('Dune Messiah', '9781000000023', 1, 1969, 2),
    ('Children of Dune', '9781000000030', 1, 1976, 2),
    ('God Emperor of Dune', '9781000000047', 1, 1981, 1),
    ('Heretics of Dune', '9781000000054', 1, 1984, 1),
    ('Chapterhouse: Dune', '9781000000061', 1, 1985, 1),
    ('The Hobbit', '9781000000078', 2, 1937, 3),
    ('The Fellowship of the Ring', '9781000000085', 2, 1954, 2),
    ('The Two Towers', '9781000000092', 2, 1954, 2),
    ('The Return of the King', '9781000000108', 2, 1955, 2),
    ('The Silmarillion', '9781000000115', 2, 1977, 1),
    ('Unfinished Tales', '9781000000122', 2, 1980, 1),
    ('Solaris', '9781000000139', 3, 1961, 2),
    ('The Cyberiad', '9781000000146', 3, 1965, 1),
    ('His Master''s Voice', '9781000000153', 3, 1968, 1),
    ('Fiasco', '9781000000160', 3, 1986, 1),
    ('The Invincible', '9781000000177', 3, 1964, 1),
    ('Eden', '9781000000184', 3, 1959, 1),
    ('Murder on the Orient Express', '9781000000191', 4, 1934, 3),
    ('And Then There Were None', '9781000000207', 4, 1939, 3),
    ('The Murder of Roger Ackroyd', '9781000000214', 4, 1926, 2),
    ('Death on the Nile', '9781000000221', 4, 1937, 2),
    ('The A.B.C. Murders', '9781000000238', 4, 1936, 1),
    ('Evil Under the Sun', '9781000000245', 4, 1941, 1),
    ('Pride and Prejudice', '9781000000252', 5, 1813, 3),
    ('Sense and Sensibility', '9781000000269', 5, 1811, 2),
    ('Emma', '9781000000276', 5, 1815, 2),
    ('Persuasion', '9781000000283', 5, 1817, 1),
    ('Mansfield Park', '9781000000290', 5, 1814, 1),
    ('Northanger Abbey', '9781000000306', 5, 1817, 1);

INSERT INTO book_genres (book_id, genre_id) VALUES
    (1, 5),
    (1, 1),
    (2, 5),
    (3, 5),
    (4, 5),
    (5, 5),
    (6, 5),
    (7, 3),
    (7, 1),
    (8, 3),
    (9, 3),
    (10, 3),
    (11, 3),
    (12, 3),
    (13, 5),
    (13, 1),
    (14, 5),
    (15, 5),
    (16, 5),
    (17, 5),
    (18, 5),
    (19, 4),
    (19, 1),
    (20, 4),
    (20, 1),
    (21, 4),
    (22, 4),
    (23, 4),
    (24, 4),
    (25, 2),
    (25, 1),
    (26, 2),
    (26, 1),
    (27, 2),
    (27, 1),
    (28, 2),
    (29, 2),
    (30, 2),
    (30, 1);

-- password_hash: заглушка, входить с этими пользователями нельзя (хэши появятся в Лаб. 9)
INSERT INTO users (email, password_hash, role, created_at) VALUES
    ('admin@booknest.test', 'demo-hash-not-for-login', 'admin', now() - interval '190 days'),
    ('librarian@booknest.test', 'demo-hash-not-for-login', 'librarian', now() - interval '180 days'),
    ('reader1@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '170 days'),
    ('reader2@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '160 days'),
    ('reader3@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '150 days'),
    ('reader4@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '140 days'),
    ('reader5@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '130 days'),
    ('reader6@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '120 days'),
    ('reader7@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '110 days'),
    ('reader8@booknest.test', 'demo-hash-not-for-login', 'reader', now() - interval '100 days');

INSERT INTO profiles (user_id, full_name, phone, birth_date) VALUES
    (1, 'Aigerim Nurzhanova', '+77010000001', DATE '1990-03-14'),
    (2, 'Dmitry Orlov', '+77010000002', DATE '1988-07-02'),
    (3, 'Aruzhan Sadykova', '+77010000003', DATE '1998-04-13'),
    (4, 'Timur Beketov', '+77010000004', DATE '1999-05-14'),
    (5, 'Madina Kassymova', '+77010000005', DATE '2000-06-15'),
    (6, 'Nikita Volkov', '+77010000006', DATE '1995-07-16'),
    (7, 'Dana Omarova', '+77010000007', DATE '1996-08-17'),
    (8, 'Ruslan Akhmetov', '+77010000008', DATE '1997-09-18'),
    (9, 'Alina Smirnova', '+77010000009', DATE '1998-01-10'),
    (10, 'Yerlan Dzhaksybekov', '+77010000010', DATE '1999-02-11');

INSERT INTO loans (user_id, book_id, loaned_at, due_at, returned_at) VALUES
    (3, 1, current_date - 60, current_date - 60 + 14, current_date - 60 + 12),
    (3, 7, current_date - 45, current_date - 45 + 14, current_date - 45 + 10),
    (3, 19, current_date - 5, current_date - 5 + 14, NULL),
    (4, 2, current_date - 70, current_date - 70 + 14, current_date - 70 + 20),
    (4, 13, current_date - 30, current_date - 30 + 14, NULL),
    (5, 25, current_date - 20, current_date - 20 + 14, NULL),
    (5, 7, current_date - 90, current_date - 90 + 14, current_date - 90 + 14),
    (5, 20, current_date - 8, current_date - 8 + 14, NULL),
    (6, 1, current_date - 40, current_date - 40 + 14, current_date - 40 + 13),
    (6, 10, current_date - 35, current_date - 35 + 14, NULL),
    (7, 19, current_date - 15, current_date - 15 + 14, NULL),
    (7, 25, current_date - 50, current_date - 50 + 14, current_date - 50 + 9),
    (8, 13, current_date - 25, current_date - 25 + 14, current_date - 25 + 25),
    (8, 2, current_date - 3, current_date - 3 + 14, NULL),
    (9, 20, current_date - 100, current_date - 100 + 14, current_date - 100 + 18),
    (9, 26, current_date - 55, current_date - 55 + 14, current_date - 55 + 11),
    (10, 8, current_date - 28, current_date - 28 + 14, NULL),
    (10, 9, current_date - 60, current_date - 60 + 14, current_date - 60 + 15),
    (4, 27, current_date - 2, current_date - 2 + 14, NULL),
    (6, 29, current_date - 80, current_date - 80 + 14, current_date - 80 + 16);
