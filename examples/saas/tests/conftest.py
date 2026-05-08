import pytest
from httpx import ASGITransport, AsyncClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

import app.auth.models
import app.models  # noqa: F401
from app.auth.utils import create_access_token, hash_password


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    SQLModel.metadata.drop_all(engine)


@pytest.fixture(name="client")
async def client_fixture(session: Session):
    from app.dependencies import get_session

    async def override_get_session():
        yield session

    from app.main import app

    app.dependency_overrides[get_session] = override_get_session
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(name="test_user")
def test_user_fixture(session: Session):
    from app.auth.models import User

    user = User(
        email="test@example.com",
        hashed_password=hash_password("testpass123"),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="superuser")
def superuser_fixture(session: Session):
    from app.auth.models import User

    user = User(
        email="admin@example.com",
        hashed_password=hash_password("adminpass123"),
        is_superuser=True,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="inactive_user")
def inactive_user_fixture(session: Session):
    from app.auth.models import User

    user = User(
        email="inactive@example.com",
        hashed_password=hash_password("inactivepass123"),
        is_active=False,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="verified_user")
def verified_user_fixture(session: Session):
    from app.auth.models import User

    user = User(
        email="verified@example.com",
        hashed_password=hash_password("verifiedpass123"),
        is_verified=True,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="auth_headers")
def auth_headers_fixture(test_user):
    token = create_access_token(str(test_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(name="superuser_headers")
def superuser_headers_fixture(superuser):
    token = create_access_token(str(superuser.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(name="inactive_user_headers")
def inactive_user_headers_fixture(inactive_user):
    token = create_access_token(str(inactive_user.id))
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(name="verified_user_headers")
def verified_user_headers_fixture(verified_user):
    token = create_access_token(str(verified_user.id))
    return {"Authorization": f"Bearer {token}"}
