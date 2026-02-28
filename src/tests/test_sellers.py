import pytest
from fastapi import status
from sqlalchemy import select

from src.models.books import Book
from src.models.sellers import Seller

API_V1_URL_PREFIX = "/api/v1/seller"

#Будем генерировать Вас как продовца, так как потом
#Будет удобно сопоставить со скриншотом из задания, который вы прикрепили
# с получившимся результатом теста, сравнив json-ответ.
#Надеюсь вы не против продать пару книг в рамках учебного приложения)
#
# POST /api/v1/seller/
@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "Max",
        "last_name": "Bekaryukov",
        # Ну тут точно лучше поставить не Вашу почту)
        "e_mail": "bek@gmail.com",
        "password": "qwerty123",
    }

    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()

    seller_id = result_data.pop("id", None)
    assert seller_id is not None, "Seller id not returned from endpoint"

    # Пароль не должен возвращаться
    assert "password" not in result_data

    assert result_data == {
        "first_name": "Max",
        "last_name": "Bekaryukov",
        "e_mail": "bek@gmail.com",
    }


@pytest.mark.asyncio()
async def test_create_seller_without_password(async_client):
    data = {
        "first_name": "Max",
        "last_name": "Bekaryukov",
        "e_mail": "bek@gmail.com",
    }

    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)
    # Поправил тут на новый чтобы тесты без warning были
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT



# GET /api/v1/seller/
@pytest.mark.asyncio()
async def test_get_all_sellers_empty(async_client):
    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"sellers": []}


@pytest.mark.asyncio()
async def test_get_all_sellers_returns_sellers_without_password(db_session, async_client):
    seller_1 = Seller(
        first_name="Ivan",
        last_name="German",
        e_mail="ivan@gmail.com",
        password="secret1",
    )
    seller_2 = Seller(
        first_name="Svetlana",
        last_name="Kobachkova",
        e_mail="svetlana@example.com",
        password="secret2",
    )

    db_session.add_all([seller_1, seller_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK

    payload = response.json()
    assert "sellers" in payload
    assert len(payload["sellers"]) == 2

    sellers = sorted(payload["sellers"], key=lambda x: x["id"])

    assert sellers == [
        {
            "id": seller_1.id,
            "first_name": "Ivan",
            "last_name": "German",
            "e_mail": "ivan@gmail.com",
        },
        {
            "id": seller_2.id,
            "first_name": "Svetlana",
            "last_name": "Kobachkova",
            "e_mail": "svetlana@example.com",
        },
    ]

    # Дополнительная проверка безопасности
    for s in payload["sellers"]:
        assert "password" not in s



# GET /api/v1/seller/{seller_id}
@pytest.mark.asyncio()
async def test_get_single_seller_with_books(db_session, async_client):
    seller = Seller(
        first_name="Max",
        last_name="Bekaryukov",
        e_mail="max@example.com",
        password="supersecret",
    )
    db_session.add(seller)
    await db_session.flush()

    book_1 = Book(
        title="Clean Code",
        author="Robert Martin",
        year=2022,
        pages=22,
        seller_id=seller.id,
    )
    book_2 = Book(
        title="Refactoring",
        author="Martin Fowler",
        year=2023,
        pages=320,
        seller_id=seller.id,
    )
    db_session.add_all([book_1, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK

    payload = response.json()

    # Пароль не должен возвращаться
    assert "password" not in payload

    assert payload["id"] == seller.id
    assert payload["first_name"] == "Max"
    assert payload["last_name"] == "Bekaryukov"
    assert payload["e_mail"] == "max@example.com"

    assert "books" in payload
    assert len(payload["books"]) == 2

    books = sorted(payload["books"], key=lambda x: x["id"])
    assert books == [
        {
            "id": book_1.id,
            "title": "Clean Code",
            "author": "Robert Martin",
            "year": 2022,
            "pages": 22,
            "seller_id": seller.id,
        },
        {
            "id": book_2.id,
            "title": "Refactoring",
            "author": "Martin Fowler",
            "year": 2023,
            "pages": 320,
            "seller_id": seller.id,
        },
    ]


@pytest.mark.asyncio()
async def test_get_single_seller_with_invalid_id(async_client):
    response = await async_client.get(f"{API_V1_URL_PREFIX}/999999")

    assert response.status_code == status.HTTP_404_NOT_FOUND


# PUT /api/v1/seller/{seller_id}
@pytest.mark.asyncio()
async def test_update_seller(db_session, async_client):
    seller = Seller(
        first_name="Old",
        last_name="Name",
        e_mail="old@example.com",
        password="dont_change_me)",
    )
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "New",
        "last_name": "Seller",
        "e_mail": "new@example.com",
    }

    response = await async_client.put(f"{API_V1_URL_PREFIX}/{seller.id}", json=data)

    assert response.status_code == status.HTTP_200_OK

    payload = response.json()
    assert payload == {
        "id": seller.id,
        "first_name": "New",
        "last_name": "Seller",
        "e_mail": "new@example.com",
    }
    assert "password" not in payload

    # Проверяем БД
    updated_seller = await db_session.get(Seller, seller.id)
    assert updated_seller is not None
    assert updated_seller.first_name == "New"
    assert updated_seller.last_name == "Seller"
    assert updated_seller.e_mail == "new@example.com"
    # Пароль не должен обновляться через этот эндпоинт
    assert updated_seller.password == "dont_change_me)"


@pytest.mark.asyncio()
async def test_update_seller_with_invalid_id(async_client):
    data = {
        "first_name": "New",
        "last_name": "Seller",
        "e_mail": "new@example.com",
    }

    response = await async_client.put(f"{API_V1_URL_PREFIX}/999999", json=data)

    assert response.status_code == status.HTTP_404_NOT_FOUND



# DELETE /api/v1/seller/{seller_id}
@pytest.mark.asyncio()
async def test_delete_seller_and_cascade_delete_books(db_session, async_client):
    seller = Seller(
        first_name="Delete",
        last_name="Me",
        e_mail="deleteme@example.com",
        password="secret",
    )
    db_session.add(seller)
    await db_session.flush()

    book_1 = Book(
        title="Book One",
        author="Author One",
        year=2024,
        pages=147,
        seller_id=seller.id,
    )
    book_2 = Book(
        title="Book Two",
        author="Author Two",
        year=2024,
        pages=324,
        seller_id=seller.id,
    )
    db_session.add_all([book_1, book_2])
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()

    deleted_seller = await db_session.get(Seller, seller.id)
    assert deleted_seller is None

    books_result = await db_session.execute(select(Book).where(Book.seller_id == seller.id))
    seller_books = books_result.scalars().all()
    assert seller_books == []


@pytest.mark.asyncio()
async def test_delete_seller_with_invalid_id(db_session, async_client):
    seller = Seller(
        first_name="Kto-to",
        last_name="torgyet",
        e_mail="natorgovalsya@example.com",
        password="secret",
    )
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id + 999}")

    assert response.status_code == status.HTTP_404_NOT_FOUND

    # Продавец остался в БД
    same_seller = await db_session.get(Seller, seller.id)
    assert same_seller is not None