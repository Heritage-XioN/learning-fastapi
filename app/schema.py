from datetime import datetime
from pydantic import BaseModel, EmailStr

# this is the base model. most of the other models are inheriting from this


class PostBase(BaseModel):
    title: str
    content: str
    published: bool = True


class CreatePost(PostBase):
    pass  # this means that it is inheriting all of the base models properties

# response schema for post


class Post(PostBase):
    id: int
    created_at: datetime
    owner_id: int
    owner: User

    class config:
        orm_mode = True


class UserCreate(BaseModel):
    email: EmailStr
    password: str

# response schema for user


class User(BaseModel):
    id: int
    email: str
    created_at: datetime

    class config:
        orm_mode = True


class UserLogin(BaseModel):
    email: EmailStr
    password: str

# response schema for user


class login(BaseModel):
    token: str
    token_type: str

    class config:
        orm_mode = True
