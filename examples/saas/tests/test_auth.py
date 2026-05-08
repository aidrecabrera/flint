import pytest
from httpx import AsyncClient
from pytest import MonkeyPatch
from sqlmodel import Session, select

from app.auth.models import EmailVerificationToken, PasswordResetToken, User
from app.auth.utils import hash_token, verify_password

pytestmark = pytest.mark.anyio


async def test_register(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "new@example.com", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "hashed_password" not in data


async def test_register_duplicate(client: AsyncClient, test_user) -> None:
    response = await client.post(
        "/api/v1/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "users.email_taken"


async def test_login(client: AsyncClient, test_user) -> None:
    response = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


async def test_login_wrong_password(client: AsyncClient, test_user) -> None:
    response = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "wrong"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth.invalid_credentials"


async def test_login_unknown_user(client: AsyncClient) -> None:
    response = await client.post(
        "/api/v1/auth/token",
        json={"email": "nobody@example.com", "password": "whatever"},
    )
    assert response.status_code == 401


async def test_me(client: AsyncClient, auth_headers: dict) -> None:
    response = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


async def test_me_unauthorized(client: AsyncClient) -> None:
    response = await client.get("/api/v1/auth/me")
    assert response.status_code == 401


async def test_inactive_user_is_blocked(
    client: AsyncClient,
    inactive_user_headers: dict,
) -> None:
    response = await client.get("/api/v1/auth/me", headers=inactive_user_headers)

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "auth.inactive_user"


async def test_refresh_rotates_refresh_token(
    client: AsyncClient,
    test_user,
) -> None:
    login = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    original_refresh_token = login.json()["refresh_token"]

    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": original_refresh_token},
    )

    assert refresh.status_code == 200
    rotated_refresh_token = refresh.json()["refresh_token"]
    assert rotated_refresh_token != original_refresh_token

    replay = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": original_refresh_token},
    )
    assert replay.status_code == 401


async def test_logout_revokes_refresh_token(
    client: AsyncClient,
    test_user,
) -> None:
    login = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    data = login.json()

    logout = await client.post(
        "/api/v1/auth/logout",
        headers={"Authorization": f"Bearer {data['access_token']}"},
        json={"refresh_token": data["refresh_token"]},
    )

    assert logout.status_code == 200
    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": data["refresh_token"]},
    )
    assert refresh.status_code == 401


async def test_revoke_all_sessions_revokes_existing_refresh_tokens(
    client: AsyncClient,
    test_user,
) -> None:
    first_response = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    first = first_response.json()
    second_response = await client.post(
        "/api/v1/auth/token",
        json={"email": "test@example.com", "password": "testpass123"},
    )
    second = second_response.json()

    response = await client.post(
        "/api/v1/auth/revoke-all-sessions",
        headers={"Authorization": f"Bearer {first['access_token']}"},
    )

    assert response.status_code == 200
    for token in (first["refresh_token"], second["refresh_token"]):
        refresh = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": token},
        )
        assert refresh.status_code == 401


async def test_admin_route_rejects_regular_user(
    client: AsyncClient,
    auth_headers: dict,
) -> None:
    response = await client.get("/api/v1/auth/admin", headers=auth_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "auth.insufficient_permissions"


async def test_admin_route_allows_superuser(
    client: AsyncClient,
    superuser_headers: dict,
) -> None:
    response = await client.get("/api/v1/auth/admin", headers=superuser_headers)

    assert response.status_code == 200


async def test_verified_route_rejects_unverified_user(
    client: AsyncClient,
    auth_headers: dict,
) -> None:
    response = await client.get("/api/v1/auth/verified", headers=auth_headers)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "auth.unverified_user"


async def test_verified_route_allows_verified_user(
    client: AsyncClient,
    verified_user_headers: dict,
) -> None:
    response = await client.get("/api/v1/auth/verified", headers=verified_user_headers)

    assert response.status_code == 200


async def test_password_reset_request_is_safe_for_unknown_email(
    client: AsyncClient,
) -> None:
    response = await client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": "nobody@example.com"},
    )

    assert response.status_code == 200
    assert response.json()["detail"] == (
        "If an account exists, password reset instructions were sent"
    )


async def test_password_reset_uses_hashed_single_use_token(
    client: AsyncClient,
    session: Session,
    test_user: User,
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr("app.auth.routes.create_refresh_token", lambda: "reset-token")

    request = await client.post(
        "/api/v1/auth/password-reset/request",
        json={"email": "test@example.com"},
    )

    assert request.status_code == 200
    assert "reset-token" not in request.text
    stored = session.exec(select(PasswordResetToken)).one()
    assert stored.token_hash == hash_token("reset-token")
    assert stored.token_hash != "reset-token"

    confirm = await client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": "reset-token", "new_password": "newpass123"},
    )

    assert confirm.status_code == 200
    session.refresh(test_user)
    assert verify_password("newpass123", test_user.hashed_password)

    reuse = await client.post(
        "/api/v1/auth/password-reset/confirm",
        json={"token": "reset-token", "new_password": "anotherpass123"},
    )
    assert reuse.status_code == 400


async def test_email_verification_uses_hashed_single_use_token(
    client: AsyncClient,
    session: Session,
    test_user: User,
    monkeypatch: MonkeyPatch,
) -> None:
    monkeypatch.setattr("app.auth.routes.create_refresh_token", lambda: "verify-token")

    request = await client.post(
        "/api/v1/auth/email-verification/request",
        json={"email": "test@example.com"},
    )

    assert request.status_code == 200
    assert "verify-token" not in request.text
    stored = session.exec(select(EmailVerificationToken)).one()
    assert stored.token_hash == hash_token("verify-token")
    assert stored.token_hash != "verify-token"

    confirm = await client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": "verify-token"},
    )

    assert confirm.status_code == 200
    session.refresh(test_user)
    assert test_user.is_verified is True

    reuse = await client.post(
        "/api/v1/auth/email-verification/confirm",
        json={"token": "verify-token"},
    )
    assert reuse.status_code == 400
