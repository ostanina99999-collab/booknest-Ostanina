"""Запросы к таблице loans."""

from datetime import date

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Loan

EAGER = (joinedload(Loan.book), joinedload(Loan.user))


class LoanRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def query(self, *, user_id: int | None = None, active_only: bool = False) -> Select[tuple[Loan]]:
        stmt = select(Loan).options(*EAGER).order_by(Loan.returned_at.is_not(None), Loan.due_at, Loan.id)
        if user_id is not None:
            stmt = stmt.where(Loan.user_id == user_id)
        if active_only:
            stmt = stmt.where(Loan.returned_at.is_(None))
        return stmt

    def get(self, loan_id: int) -> Loan | None:
        return self.db.scalar(select(Loan).where(Loan.id == loan_id).options(*EAGER))

    def count_active(self, book_id: int) -> int:
        stmt = select(func.count(Loan.id)).where(Loan.book_id == book_id, Loan.returned_at.is_(None))
        return self.db.scalar(stmt) or 0

    def add(self, *, user_id: int, book_id: int, due_at: date) -> Loan:
        loan = Loan(user_id=user_id, book_id=book_id, loaned_at=date.today(), due_at=due_at)
        self.db.add(loan)
        self.db.commit()
        return self.get(loan.id)  # type: ignore[return-value]

    def mark_returned(self, loan: Loan) -> Loan:
        loan.returned_at = date.today()
        self.db.commit()
        return loan
