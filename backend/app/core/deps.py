"""Зависимости FastAPI: репозитории, сервисы и три уровня проверки доступа."""

from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, Path
from fastapi.security import OAuth2PasswordBearer

from app.core.errors import ForbiddenError, NotFoundError, UnauthorizedError
from app.core.security import InvalidTokenError, decode_token
from app.db import DbDep
from app.models import Loan, User
from app.repositories.authors import AuthorRepository
from app.repositories.books import BookRepository
from app.repositories.loans import LoanRepository
from app.repositories.users import UserRepository
from app.services.loans import LoanService

STAFF = ("librarian", "admin")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token", auto_error=False)


def get_author_repo(db: DbDep) -> AuthorRepository:
    return AuthorRepository(db)


def get_book_repo(db: DbDep) -> BookRepository:
    return BookRepository(db)


def get_user_repo(db: DbDep) -> UserRepository:
    return UserRepository(db)


def get_loan_repo(db: DbDep) -> LoanRepository:
    return LoanRepository(db)


AuthorRepoDep = Annotated[AuthorRepository, Depends(get_author_repo)]
BookRepoDep = Annotated[BookRepository, Depends(get_book_repo)]
UserRepoDep = Annotated[UserRepository, Depends(get_user_repo)]
LoanRepoDep = Annotated[LoanRepository, Depends(get_loan_repo)]


def get_loan_service(loans: LoanRepoDep, books: BookRepoDep) -> LoanService:
    return LoanService(loans, books)


LoanServiceDep = Annotated[LoanService, Depends(get_loan_service)]


# 1. Аутентификация: кто это? auto_error=False: ответ без токена тоже отдаём в едином формате
def get_current_user(token: Annotated[str | None, Depends(oauth2_scheme)], users: UserRepoDep) -> User:
    unauthorized = UnauthorizedError("Не удалось подтвердить учётные данные")
    try:
        user = users.get(decode_token(token or "", "access"))
    except InvalidTokenError:
        raise unauthorized from None
    if user is None or not user.is_active:
        raise unauthorized
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


# 2. Авторизация по роли: что ему разрешено? Роль берётся из базы, а не из токена
def require_role(*roles: str) -> Callable[[User], User]:
    def dependency(user: CurrentUser) -> User:
        if user.role not in roles:
            raise ForbiddenError("Недостаточно прав")
        return user

    return dependency


# 3. Авторизация на объекте: принадлежит ли ему эта выдача? (защита от IDOR)
def get_own_loan(loan_id: Annotated[int, Path(ge=1)], user: CurrentUser, loans: LoanRepoDep) -> Loan:
    loan = loans.get(loan_id)
    if loan is None or (loan.user_id != user.id and user.role not in STAFF):
        # 404, а не 403: иначе мы подтвердили бы, что чужая выдача существует
        raise NotFoundError(f"Выдача {loan_id} не найдена")
    return loan


OwnLoan = Annotated[Loan, Depends(get_own_loan)]
