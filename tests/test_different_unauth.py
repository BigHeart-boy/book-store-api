import pytest
from httpx import ASGITransport, AsyncClient

from book_app.main import create_application
from book_app.models.pydantic import fake_regular_us
from book_app.security.auth import get_cur_us

@pytest.fixture
def app():
    return create_application()

async def test_core(app):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/books")
        assert response.status_code == 401

async def test_create(create_test_db):
    client, app = create_test_db

    app.dependency_overrides[get_cur_us] = fake_regular_us
    body = {"title": "test", "description": "test", "author": "admin"}

    response = await client.post("/upload", json=body)
    
    assert response.status_code == 403

    update_body = {"title": "a new test", "description": "new test", "author": "admin"}

    response = await client.patch("/upload/1", json=update_body)

    assert response.status_code == 403

    remove_form = {"id": 1}

    response = await client.post("/delete", json=remove_form)

    assert response.status_code == 403