from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from book_app.models.sql import User
from book_app.security.auth import hashed_password
from book_app.security.config import get_settings
from book_app.security.db import engine

settings = get_settings()

router = APIRouter()

@router.post("/token")
async def start(data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    payload = {}
    async with AsyncSession(engine) as session:
        us_pas = await session.execute(select(User.password).where(User.username==data.username))
        pas = us_pas.scalar_one_or_none()
        if pas != None:
            if hashed_password.verify(data.password, pas):
                payload["sub"] = data.username
                payload["exp"] = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
                return {"access_token": jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm), "token_type": "bearer"}
            else:
                raise HTTPException(403, "Wrong Password")
        else:
            raise HTTPException(
                status_code=401,
                detail="User doesn't exist"
            )