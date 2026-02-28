from pydantic import AliasChoices, BaseModel, Field

from src.schemas.books import ReturnedBook

__all__ = [
    "IncomingSeller",
    "UpdateSeller",
    "ReturnedSeller",
    "ReturnedSellerWithBooks",
    "ReturnedAllSellers",
]


# Общие публичные поля продавца, как и надо без password
class BaseSellerPublic(BaseModel):
    first_name: str
    last_name: str
    #тут вот случилось некоторое разночтение, в тексте задания
    # сказано e_mail, а на картинке как получать данные в json-массиве
    # там email, но в целом это не беда)
    #мы можем поддерживать оба варианта входного ключа, как e_mail, так и email
    # За счет алиаса
    e_mail: str = Field(validation_alias=AliasChoices("e_mail", "email"))


# Схема регистрации продавца POST /seller
class IncomingSeller(BaseSellerPublic):
    password: str


# Схема обновления продавца PUT /seller/{seller_id}
# без password и без книг
class UpdateSeller(BaseSellerPublic):
    pass


# Краткая схема продавца для списка
class ReturnedSeller(BaseSellerPublic):
    id: int


# Полная схема продавца с книгами
class ReturnedSellerWithBooks(ReturnedSeller):
    books: list[ReturnedBook] = Field(default_factory=list)


# Схема ответа для списка продавцов
class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller]