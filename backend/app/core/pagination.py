"""Пагинация: зависимость Pagination и типизированный конверт Page[T]."""

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Query
from pydantic import BaseModel, Field


class Page[T](BaseModel):
    """Конверт ответа для всех списков."""

    items: list[T]
    total: int = Field(ge=0, description="Сколько записей всего (без учёта страниц)")
    page: int = Field(ge=1, description="Номер текущей страницы")
    size: int = Field(ge=1, description="Размер страницы")


@dataclass(frozen=True)
class Pagination:
    page: int
    size: int

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

    def paginate[T](self, items: Sequence[T]) -> Page[T]:
        window = list(items[self.offset : self.offset + self.size])
        return Page(items=window, total=len(items), page=self.page, size=self.size)


def get_pagination(
    page: Annotated[int, Query(ge=1, description="Номер страницы, начиная с 1")] = 1,
    size: Annotated[int, Query(ge=1, le=100, description="Записей на странице, 1–100")] = 20,
) -> Pagination:
    return Pagination(page=page, size=size)


PaginationDep = Annotated[Pagination, Depends(get_pagination)]
