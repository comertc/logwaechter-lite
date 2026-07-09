from fastapi.testclient import TestClient


def test_register_returns_token_and_creates_user(client: TestClient) -> None:
    response = client.post(
        "/api/auth/register",
        json={
            "email": "user@example.com",
            "password": "secure-password",
            "password_confirmation": "secure-password",
        },
    )

    assert response.status_code == 201
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_accepts_valid_credentials(client: TestClient) -> None:
    payload = {
        "email": "user@example.com",
        "password": "secure-password",
        "password_confirmation": "secure-password",
    }
    client.post("/api/auth/register", json=payload)

    response = client.post(
        "/api/auth/login",
        json={"email": payload["email"], "password": payload["password"]},
    )

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_login_accepts_seeded_local_demo_address(client: TestClient, db_session) -> None:
    from app.config.security import hash_password
    from app.models.user import User

    db_session.add(
        User(
            email="demo@logwaechter.local",
            password_hash=hash_password("demo-password"),
        )
    )
    db_session.commit()

    response = client.post(
        "/api/auth/login",
        json={
            "email": "demo@logwaechter.local",
            "password": "demo-password",
        },
    )

    assert response.status_code == 200
    token = response.json()["access_token"]
    me_response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "demo@logwaechter.local"


def test_me_rejects_unauthenticated_request(client: TestClient) -> None:
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_user(client: TestClient, auth_headers: dict[str, str]) -> None:
    response = client.get("/api/auth/me", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "analyst@example.com"


def test_register_rejects_duplicate_email(client: TestClient) -> None:
    payload = {
        "email": "user@example.com",
        "password": "secure-password",
        "password_confirmation": "secure-password",
    }
    client.post("/api/auth/register", json=payload)

    response = client.post("/api/auth/register", json=payload)

    assert response.status_code == 409
