import pytest

from book_app.main import create_application

@pytest.fixture
def app():
    return create_application()

async def test_successful_crud(create_test_db):
    client, app = create_test_db

    body = {"title": "test", "description": "test", "author": "admin"}

    response = await client.post("/upload", json=body)

    assert response.status_code == 200
    assert response.json() == {"message": "Book was created"}

    update_body = {"title": "a new test", "description": "new test", "author": "admin"}

    response = await client.patch("/upload/1", json=update_body)

    assert response.status_code == 200
    assert response.json() == {"message": "Book was changed"}
    
    response = await client.post("/delete", json={"id": 1})

    assert response.status_code == 200
    assert response.json() == {"message": "Book was deleted"}
    
    response = await client.get("/books")

    assert response.status_code == 200

async def test_unsuccessful_crud(create_test_db):
    client, app = create_test_db

    body = {"title": "test", "description": "test", "author": "admin"}

    _ = await client.post("/upload", json=body)

    response = await client.post("/upload", json=body)

    assert response.status_code == 409
    assert response.json() == {"detail": "Book with this name already exists"}

    random = {"title": "random", "description": "random", "author": "random"}

    response = await client.patch("/upload/2", json=random)

    assert response.status_code == 404
    assert response.json() == {"detail": "Book doesn't exist"}

    response = await client.post("/delete", json={"id": 2})

    assert response.status_code == 404
    assert response.json() == {"detail": "Book doesn't exist"}