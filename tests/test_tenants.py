# tests/test_tenants.py
import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_create_tenant(client, test_token):
    response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Test Tenant",
            "subdomain": "test-tenant",
            "primary_contact_name": "John Doe",
            "primary_contact_email": "john@example.com",
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Test Tenant"
    assert data["subdomain"] == "test-tenant"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_tenant(client, test_token):
    # First create a tenant
    create_response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Get Tenant Test",
            "subdomain": "get-tenant-test",
            "primary_contact_name": "Jane Doe",
            "primary_contact_email": "jane@example.com",
        },
    )
    tenant_id = create_response.json()["id"]

    # Now retrieve it
    response = await client.get(
        f"/api/tenants/{tenant_id}", headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Get Tenant Test"
    assert data["subdomain"] == "get-tenant-test"


@pytest.mark.asyncio
async def test_list_tenants(client, test_token):
    # Create a few tenants
    for i in range(3):
        await client.post(
            "/api/tenants",
            headers={"Authorization": f"Bearer {test_token}"},
            json={
                "name": f"List Test Tenant {i}",
                "subdomain": f"list-test-tenant-{i}",
                "primary_contact_name": "List Test",
                "primary_contact_email": f"list{i}@example.com",
            },
        )

    # List tenants
    response = await client.get(
        "/api/tenants", headers={"Authorization": f"Bearer {test_token}"}
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "items" in data
    assert len(data["items"]) >= 3


@pytest.mark.asyncio
async def test_update_tenant(client, test_token):
    # Create a tenant
    create_response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Update Test Tenant",
            "subdomain": "update-test-tenant",
            "primary_contact_name": "Update Test",
            "primary_contact_email": "update@example.com",
        },
    )
    tenant_id = create_response.json()["id"]

    # Update it
    response = await client.put(
        f"/api/tenants/{tenant_id}",
        headers={"Authorization": f"Bearer {test_token}"},
        json={"name": "Updated Tenant Name", "primary_contact_name": "Updated Contact"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Updated Tenant Name"
    assert data["primary_contact_name"] == "Updated Contact"
    assert data["subdomain"] == "update-test-tenant"  # Unchanged
