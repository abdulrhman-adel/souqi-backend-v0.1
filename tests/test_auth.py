# tests/test_auth.py
import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_register_user(client):
    response = await client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "Password123!",
            "full_name": "New User",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert data["full_name"] == "New User"
    assert "id" in data


@pytest.mark.asyncio
async def test_login_user(client, test_user, db_session):
    # Update test user password with a known hashed version
    from app.auth.password import get_password_hash

    hashed_password = get_password_hash("testpassword")

    test_user.hashed_password = hashed_password
    db_session.add(test_user)
    await db_session.commit()

    response = await client.post(
        "/api/auth/token",
        data={"username": test_user.email, "password": "testpassword"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_get_current_user(client, test_token):
    response = await client.get(
        "/api/users/me", headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_login_with_wrong_password(client, test_user):
    response = await client.post(
        "/api/auth/token",
        data={"username": test_user.email, "password": "wrongpassword"},
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.asyncio
async def test_get_user_unauthorized(client):
    response = await client.get("/api/users/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
