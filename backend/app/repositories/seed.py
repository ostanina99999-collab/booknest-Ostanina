"""Демонстрационные данные, чтобы Swagger UI не открывался пустым."""

from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.schemas.author import AuthorCreate
from app.schemas.book import BookCreate

AUTHORS = [
    ("Frank Herbert", "USA", 1920),
    ("J. R. R. Tolkien", "United Kingdom", 1892),
    ("Stanisław Lem", "Poland", 1921),
    ("Agatha Christie", "United Kingdom", 1890),
    ("Jane Austen", "United Kingdom", 1775),
    ("Мухтар Ауэзов", "Kazakhstan", 1897),
]

# (название, ISBN, номер автора в списке выше, жанр, год, доступна)
BOOKS = [
    ("Dune", "9780441013593", 1, "scifi", 1965, True),
    ("The Hobbit", "9780547928227", 2, "fantasy", 1937, True),
    ("The Lord of the Rings", "9780261103573", 2, "fantasy", 1954, False),
    ("Solaris", "9780156027601", 3, "scifi", 1961, True),
    ("Murder on the Orient Express", "9780062693662", 4, "detective", 1934, True),
    ("And Then There Were None", "9780226632520", 4, "detective", 1939, True),
    ("Pride and Prejudice", "9780141439518", 5, "romance", 1813, True),
    ("Emma", "9780329499945", 5, "romance", 1815, False),
    ("Абай жолы", "9780375704543", 6, "novel", 1942, True),
]


def seed_demo_data(authors: AuthorRepository, books: BookRepository) -> None:
    if authors.list() or books.list():
        return
    created = [authors.add(AuthorCreate(name=n, country=c, birth_year=y)) for n, c, y in AUTHORS]
    for title, isbn, author_index, genre, year, available in BOOKS:
        books.add(
            BookCreate(
                title=title,
                isbn=isbn,
                author_id=created[author_index - 1].id,
                genre=genre,
                year=year,
                available=available,
            )
        )
