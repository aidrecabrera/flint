from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import select

from app.auth.dependencies import CurrentUser
from app.auth.models import User
from app.auth.schemas import Token, UserCreate, UserRead
from app.auth.utils import (
    DUMMY_HASH,
    create_access_token,
    hash_password,
    verify_password,
)
from app.dependencies import SessionDep
from app.errors import BadRequest, Unauthorized

router = APIRouter()


@router.post("/token", response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
) -> Token:
    user = session.exec(select(User).where(User.email == form_data.username)).first()

    if not user:
        verify_password(form_data.password, DUMMY_HASH)
        raise Unauthorized(detail="Incorrect email or password")

    if not verify_password(form_data.password, user.hashed_password):
        raise Unauthorized(detail="Incorrect email or password")

    return Token(access_token=create_access_token(str(user.id)))


@router.post("/register", response_model=UserRead, status_code=201)
def register(
    data: UserCreate,
    session: SessionDep,
) -> User:
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing is not None:
        raise BadRequest(detail="Email already registered")

    user = User(email=data.email, hashed_password=hash_password(data.password))
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/me", response_model=UserRead)
def me(current_user: CurrentUser) -> User:
    return current_user
