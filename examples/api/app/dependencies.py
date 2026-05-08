from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlmodel import Session

from app.db import engine


async def get_session() -> AsyncGenerator[Session, None]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
