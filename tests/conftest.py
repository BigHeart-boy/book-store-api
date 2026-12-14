from fastapi.security import OAuth2PasswordBearer
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
import pytest_asyncio

from book_app.main import create_application
from book_app.models.pydantic import fake_us
from book_app.security.auth import get_cur_us
from book_app.security.config import get_settings
from book_app.security.db import Base, get_session


app = create_application()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
setting = get_settings()



fake_user = fake_us()

@pytest_asyncio.fixture
async def create_test_db():

    async def fake_session():
        async with AsyncSession(engine) as session:
            yield session
    
    engine = create_async_engine(setting.test_database_url, echo=True)

    async with engine.begin() as engine_async:
        await engine_async.run_sync(Base.metadata.create_all)

    app.dependency_overrides[get_cur_us] = fake_us
    app.dependency_overrides[get_session] = fake_session

    transport = ASGITransport(app=app)

    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client, app

    async with engine.begin() as delete:
        await delete.run_sync(Base.metadata.drop_all)
    
    app.dependency_overrides.clear()
        
