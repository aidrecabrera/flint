from sqlmodel import Field

from app.models import BaseModel


class User(BaseModel, table=True):
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_active: bool = Field(default=True)
