import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture(name="client")
async def client_fixture():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as client:
        yield client
