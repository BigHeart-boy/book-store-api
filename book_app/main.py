from contextlib import asynccontextmanager

from fastapi import FastAPI

from book_app.api import books, register, start
from book_app.security.db import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin():
        yield


def create_application() -> FastAPI:
    application = FastAPI(lifespan=lifespan)
    
    application.include_router(books.router, tags=["books"])
    application.include_router(register.router, tags=["store"])
    application.include_router(start.router, tags=["store"])
    
    return application

app = create_application()