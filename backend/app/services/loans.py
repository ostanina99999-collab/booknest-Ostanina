"""Главное бизнес-правило BookNest: нельзя выдать книгу, если свободных экземпляров нет."""

from datetime import date, timedelta

from app.core.errors import ConflictError, NotFoundError
from app.models import Loan, User
from app.repositories.books import BookRepository
from app.repositories.loans import LoanRepository

DEFAULT_LOAN_DAYS = 14


class LoanService:
    def __init__(self, loans: LoanRepository, books: BookRepository) -> None:
        self.loans = loans
        self.books = books

    def issue(self, user: User, book_id: int, due_at: date | None) -> Loan:
        book = self.books.lock(book_id)  # строка книги заблокирована до commit
        if book is None:
            raise NotFoundError(f"Книга {book_id} не найдена")
        if self.loans.count_active(book_id) >= book.total_copies:
            raise ConflictError("Свободных экземпляров нет")
        return self.loans.add(
            user_id=user.id, book_id=book_id, due_at=due_at or date.today() + timedelta(days=DEFAULT_LOAN_DAYS)
        )

    def give_back(self, loan: Loan) -> Loan:
        if loan.returned_at is not None:
            raise ConflictError("Книга уже возвращена")
        return self.loans.mark_returned(loan)
