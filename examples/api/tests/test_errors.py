import pytest
from httpx import AsyncClient

from app.config import Settings


@pytest.mark.anyio
async def test_error_response_includes_code_and_request_id(
    client: AsyncClient,
) -> None:
    response = await client.get(
        "/missing",
        headers={"X-Request-ID": "test-request-id"},
    )

    assert response.status_code == 404
    assert response.headers["X-Request-ID"] == "test-request-id"
    assert response.json() == {
        "error": {
            "code": "request.not_found",
            "message": "Not Found",
            "request_id": "test-request-id",
        }
    }


def test_production_rejects_debug_mode() -> None:
    with pytest.raises(ValueError, match="DEBUG must be false"):
        Settings(
            APP_ENV="production",
            DEBUG=True,
            BACKEND_CORS_ORIGINS=["https://example.com"],
            COOKIE_SECURE=True,
        )


def test_production_rejects_wildcard_cors() -> None:
    with pytest.raises(ValueError, match="CORS_ORIGINS"):
        Settings(
            APP_ENV="production",
            DEBUG=False,
            BACKEND_CORS_ORIGINS=["*"],
            COOKIE_SECURE=True,
        )


def test_production_rejects_insecure_cookie_settings() -> None:
    with pytest.raises(ValueError, match="COOKIE_SECURE"):
        Settings(
            APP_ENV="production",
            DEBUG=False,
            BACKEND_CORS_ORIGINS=["https://example.com"],
            COOKIE_SECURE=False,
        )
