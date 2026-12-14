from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from book_app.models.pydantic import bookupd, create_book, remove_form
from book_app.models.sql import Book, User
from book_app.security.auth import get_cur_us
from book_app.security.db import get_session

router = APIRouter()

@router.post("/upload")
async def upload_a_book(data: create_book, person: Annotated[User, Depends(get_cur_us)], session: Annotated[AsyncSession, Depends(get_session)]):
    if person.admin != True:
        raise HTTPException(403,"You don't have permission")
    
    book = Book(
        title=data.title,
        description=data.description,
        date=datetime.now(UTC),
        author=data.author
    )

    session.add(book)

    try:
        await session.commit()
    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Book with this name already exists"
        )
    return {"message": "Book was created"}

@router.patch("/upload/{book_id}")
async def update_a_book(book_id: int, upd_data: bookupd, person: Annotated[User, Depends(get_cur_us)], session: Annotated[AsyncSession, Depends(get_session)]):
    if person.admin != True:
        raise HTTPException(403, "You don't have permission")
    upd_data = upd_data.model_dump(exclude_unset=True)
    
    book = await session.execute(select(Book).where(Book.id == book_id))
    book = book.scalar_one_or_none()
    if book != None:
        for key, value in upd_data.items():
            setattr(book, key, value)
    else:
        raise HTTPException(404, "Book doesn't exist")
    
    await session.commit()

    return {"message": "Book was changed"}

@router.post("/delete")
async def delete_a_book(data: remove_form, person: Annotated[User, Depends(get_cur_us)], session: Annotated[AsyncSession, Depends(get_session)]):
    if person.admin != True:
        raise HTTPException(403, "You don't have permission")
    
    book = await session.execute(select(Book).where(Book.id == data.id))
    book = book.scalar_one_or_none()
    if book != None:
        await session.delete(book)

        await session.commit()
    else:
        raise HTTPException(404, "Book doesn't exist")
    
    return {"message": "Book was deleted"}
    

@router.get("/books")
async def see_books(person: Annotated[User, Depends(get_cur_us)], session: Annotated[AsyncSession, Depends(get_session)]):
    books = await session.execute(select(Book))
    return books.scalars().all()