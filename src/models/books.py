# Немного изменю код чтобы Pylance не ругался на циклические ссылки
from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import BaseModel

if TYPE_CHECKING:
    from .sellers import Seller

COUNTER = 0  # Каунтер, иметирующий присвоение id в базе данных

# симулируем хранилище данных. Просто сохраняем объекты в память, в словаре.
# {0: {"id": 1, "title": "blabla", ...., "year": 2023}}
fake_storage = {}


# ORM
class Book(BaseModel):
    __tablename__ = "books_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    author: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[int] = mapped_column(nullable=True)
    pages: Mapped[int]

    #Пока делаю nullable=True, чтобы не сломать 
    # старые books-эндпоинты/тесты на промежуточном этапе
    seller_id: Mapped[int | None] = mapped_column(
        ForeignKey("sellers_table.id", ondelete="CASCADE"),
        nullable=True,
    )

    # Связь много книг - 1 продавец
    seller: Mapped["Seller | None"] = relationship(
        back_populates="books",
    )