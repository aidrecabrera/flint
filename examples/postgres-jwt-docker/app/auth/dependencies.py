from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import select

from app.auth.models import User
from app.auth.utils import decode_access_token
from app.dependencies import SessionDep
from app.errors import Unauthorized

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: SessionDep,
) -> User:
    user_id = decode_access_token(token)
    if user_id is None:
        raise Unauthorized(detail="Invalid token")

    user = session.exec(select(User).where(User.id == UUID(user_id))).first()

    if user is None:
        raise Unauthorized(detail="User not found")

    return user


def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    if not current_user.is_active:
        raise Unauthorized(detail="Inactive user")
    return current_user


CurrentUser = Annotated[User, Depends(get_current_active_user)]
