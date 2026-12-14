from typing import Annotated

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from book_app.models.sql import User
from book_app.security.config import get_settings
from book_app.security.db import engine

settings = get_settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
hashed_password = PasswordHash.recommended()

def password_hashed(password: str):
    hash = hashed_password.hash(password)
    return hash

async def get_cur_us(token: Annotated[str, Depends(oauth2_scheme)]):
    us = jwt.decode(token, settings.secret_key, algorithms=settings.algorithm)
    async with AsyncSession(engine) as session:
        person = await session.execute(
            select(User).where(us.get("sub") == User.username)
        )
        person = person.scalar_one_or_none()

        if person == None:
            raise HTTPException(404, "User doesn't exist")
        return person
