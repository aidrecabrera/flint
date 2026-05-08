from typing import Annotated
from uuid import UUID

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from app.auth.models import User
from app.auth.utils import TokenDecodeError, decode_access_token
from app.dependencies import SessionDep
from app.errors import Forbidden, Unauthorized

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: SessionDep,
    request: Request,
) -> User:
    try:
        user_id = decode_access_token(token)
    except TokenDecodeError as exc:
        raise Unauthorized(detail=exc.detail, code=exc.code) from exc

    user = session.exec(select(User).where(User.id == UUID(user_id))).first()

    if user is None:
        raise Unauthorized(detail="User not found", code="auth.invalid_credentials")

    request.state.user_id = str(user.id)
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise Unauthorized(detail="Inactive user", code="auth.inactive_user")
    return current_user


CurrentUser = Annotated[User, Depends(get_current_active_user)]


async def require_verified_user(current_user: CurrentUser) -> User:
    if not current_user.is_verified:
        raise Forbidden(
            detail="Verified account required",
            code="auth.unverified_user",
        )
    return current_user


async def require_superuser(current_user: CurrentUser) -> User:
    if not current_user.is_superuser:
        raise Forbidden(detail="Admin privileges required")
    return current_user


VerifiedUser = Annotated[User, Depends(require_verified_user)]
Superuser = Annotated[User, Depends(require_superuser)]
