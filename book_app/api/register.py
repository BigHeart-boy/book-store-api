from fastapi import APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from book_app.models.pydantic import CreateUser
from book_app.models.sql import User
from book_app.security.auth import password_hashed
from book_app.security.db import engine

router = APIRouter()

@router.post("/register", status_code=200)
async def register(data: CreateUser):
    hashed_pass = password_hashed(data.password)
    async with AsyncSession(engine) as session:
        us = User(
            username=data.name,
            password=hashed_pass,
            admin=data.admin
        )
        session.add_all([us])

        try:
            await session.commit()
        except IntegrityError:
            raise HTTPException(
                status_code=409,
                detail="Username exists"
            )
        return {"message": "User created!"}