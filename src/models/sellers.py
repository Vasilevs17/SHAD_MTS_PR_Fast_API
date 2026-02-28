# И тут аналогично добавим тайпчекинг
from __future__ import annotations
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .base import BaseModel

if TYPE_CHECKING:
    from .books import Book

# Стараюсь тут, да и в принципе воссоздать похожую
# на вашу структуру, Максим, и разобраться в этом)
# надеюсь получиться архитектурно/логически продложить
# оформление приложения
class Seller(BaseModel):
    __tablename__ = "sellers_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    e_mail: Mapped[str] = mapped_column(String(120), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(String(255), nullable=False)

    #Связь один ко многим 1 продавец - много книг
    # И решил добавит каскадное удаление
    # Если продавца удаляем, то и книги также удаляем
    books: Mapped[list["Book"]] = relationship(
        back_populates="seller",
        cascade="all, delete-orphan",
    )