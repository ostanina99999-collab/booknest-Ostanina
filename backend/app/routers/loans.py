"""Ресурс loans: читатель видит только свои выдачи, библиотекарь — все."""

from typing import Annotated, Any

from fastapi import APIRouter, Query, Response

from app.core.deps import STAFF, CurrentUser, LoanRepoDep, LoanServiceDep, OwnLoan
from app.core.errors import error_doc
from app.core.pagination import Page, PaginationDep
from app.db import DbDep
from app.models import Loan
from app.schemas.loan import LoanCreate, LoanRead, LoanUpdate

router = APIRouter(prefix="/loans", tags=["loans"], responses={401: error_doc("Нет действительного токена")})


@router.get("", response_model=Page[LoanRead], summary="Выдачи: свои (reader) или все (librarian)")
def list_loans(
    pagination: PaginationDep,
    db: DbDep,
    loans: LoanRepoDep,
    user: CurrentUser,
    active_only: Annotated[bool, Query(description="Только невозвращённые")] = False,
) -> dict[str, Any]:
    owner = None if user.role in STAFF else user.id
    return pagination.paginate(db, loans.query(user_id=owner, active_only=active_only))


@router.get(
    "/{loan_id}",
    response_model=LoanRead,
    summary="Одна выдача",
    responses={404: error_doc("Выдачи нет или она чужая")},
)
def get_loan(loan: OwnLoan) -> Loan:
    return loan


@router.post(
    "",
    response_model=LoanRead,
    status_code=201,
    summary="Взять книгу",
    responses={404: error_doc("Книги нет"), 409: error_doc("Свободных экземпляров нет")},
)
def create_loan(payload: LoanCreate, response: Response, user: CurrentUser, service: LoanServiceDep) -> Loan:
    loan = service.issue(user, payload.book_id, payload.due_at)
    response.headers["Location"] = f"/api/v1/loans/{loan.id}"
    return loan


@router.patch(
    "/{loan_id}",
    response_model=LoanRead,
    summary="Вернуть книгу",
    responses={404: error_doc("Выдачи нет или она чужая"), 409: error_doc("Книга уже возвращена")},
)
def return_loan(_: LoanUpdate, loan: OwnLoan, service: LoanServiceDep) -> Loan:
    return service.give_back(loan)
