from datetime import datetime
from uuid import UUID

from sqlmodel import Field

from app.models import BaseModel


class User(BaseModel, table=True):
    email: str = Field(unique=True, index=True)
    hashed_password: str
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    is_superuser: bool = Field(default=False)


class RefreshToken(BaseModel, table=True):
    user_id: UUID = Field(foreign_key="user.id", index=True)
    token_hash: str = Field(unique=True, index=True)
    expires_at: datetime
    revoked_at: datetime | None = Field(default=None)
    last_used_at: datetime | None = Field(default=None)
    user_agent: str | None = Field(default=None, max_length=255)
    ip_address: str | None = Field(default=None, max_length=64)
    replaced_by_token_id: UUID | None = Field(
        default=None,
        foreign_key="refreshtoken.id",
    )


class PasswordResetToken(BaseModel, table=True):
    user_id: UUID = Field(foreign_key="user.id", index=True)
    token_hash: str = Field(unique=True, index=True)
    expires_at: datetime
    used_at: datetime | None = Field(default=None)


class EmailVerificationToken(BaseModel, table=True):
    user_id: UUID = Field(foreign_key="user.id", index=True)
    token_hash: str = Field(unique=True, index=True)
    expires_at: datetime
    used_at: datetime | None = Field(default=None)
