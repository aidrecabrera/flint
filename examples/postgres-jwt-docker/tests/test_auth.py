from fastapi.testclient import TestClient


def test_register(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={"email": "new@example.com", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "hashed_password" not in data


def test_register_duplicate(client: TestClient, test_user) -> None:
    response = client.post(
        "/auth/register",
        json={"email": "test@example.com", "password": "password123"},
    )
    assert response.status_code == 400


def test_login(client: TestClient, test_user) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "testpass123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client: TestClient, test_user) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "test@example.com", "password": "wrong"},
    )
    assert response.status_code == 401


def test_login_unknown_user(client: TestClient) -> None:
    response = client.post(
        "/auth/token",
        data={"username": "nobody@example.com", "password": "whatever"},
    )
    assert response.status_code == 401


def test_me(client: TestClient, auth_headers: dict) -> None:
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_me_unauthorized(client: TestClient) -> None:
    response = client.get("/auth/me")
    assert response.status_code == 401
