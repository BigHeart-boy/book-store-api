from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from book_app.security.config import get_settings

settings = get_settings()

engine = create_async_engine(settings.database_url, echo=True)

async def get_session():
    async with AsyncSession(engine) as session:
        yield session

class Base(DeclarativeBase):
    pass