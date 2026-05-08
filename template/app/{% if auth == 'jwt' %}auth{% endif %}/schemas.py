from datetime import datetime
from uuid import UUID

from sqlmodel import SQLModel


class UserCreate(SQLModel):
    email: str
    password: str


class UserRead(SQLModel):
    id: UUID
    email: str
    is_active: bool
    is_verified: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(SQLModel):
    email: str
    password: str


class Token(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenData(SQLModel):
    username: str | None = None


class RefreshRequest(SQLModel):
    refresh_token: str


class PasswordResetRequest(SQLModel):
    email: str


class PasswordResetConfirm(SQLModel):
    token: str
    new_password: str


class EmailVerificationRequest(SQLModel):
    email: str


class EmailVerificationConfirm(SQLModel):
    token: str


class Message(SQLModel):
    detail: str
