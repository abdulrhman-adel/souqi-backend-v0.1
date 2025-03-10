# tests/test_tenant_api.py
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.auth.jwt import create_access_token

def test_create_tenant(client: TestClient, test_user_token):
    # Arrange
    tenant_data = {
        "name": "API Test Tenant",
        "subdomain": "apitest",
        "description": "Testing the API"
    }

    # Act
    response = client.post(
        "/api/tenants/",
        json=tenant_data,
        headers={"Authorization": f"Bearer {test_user_token}"}
    )

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "API Test Tenant"
    assert data["subdomain"] == "apitest"
    assert "id" in data