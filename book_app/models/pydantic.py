from datetime import datetime

from pydantic import BaseModel


class create_book(BaseModel):
    title: str
    description: str
    author: str

class remove_form(BaseModel):
    id: int

class bookupd(BaseModel):
    title: str | None = None
    description: str | None = None
    date: datetime | None = None
    author: str | None = None

class CreateUser(BaseModel):
    name: str
    password: str
    admin: bool

class fake_us(BaseModel):
    name: str = "Test"
    admin: bool = True

class fake_regular_us(BaseModel):
    name: str = "Default Test"
    admin: bool = False