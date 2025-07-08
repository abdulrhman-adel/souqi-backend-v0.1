# tests/test_templates.py
import pytest
from fastapi import status


@pytest.mark.asyncio
async def test_create_template(client, test_token):
    # First create a tenant to associate with the template
    tenant_response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Template Test Tenant",
            "subdomain": "template-test",
            "primary_contact_name": "Template Tester",
            "primary_contact_email": "templates@example.com",
        },
    )
    tenant_id = tenant_response.json()["id"]

    # Now create a template
    response = await client.post(
        "/api/templates",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Test Template",
            "description": "A test template for unit testing",
            "type": "page",
            "tenant_id": tenant_id,
            "content": {
                "html": "<div>Test template content</div>",
                "css": ".test { color: red; }",
            },
        },
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Test Template"
    assert data["type"] == "page"
    assert "id" in data


@pytest.mark.asyncio
async def test_get_template(client, test_token):
    # Create tenant and template first
    tenant_response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Get Template Test Tenant",
            "subdomain": "get-template-test",
            "primary_contact_name": "Get Template Tester",
            "primary_contact_email": "get-templates@example.com",
        },
    )
    tenant_id = tenant_response.json()["id"]

    template_response = await client.post(
        "/api/templates",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "Get Test Template",
            "description": "A template to retrieve",
            "type": "page",
            "tenant_id": tenant_id,
            "content": {
                "html": "<div>Get template content</div>",
                "css": ".get-test { color: blue; }",
            },
        },
    )
    template_id = template_response.json()["id"]

    # Now get the template
    response = await client.get(
        f"/api/templates/{template_id}",
        headers={"Authorization": f"Bearer {test_token}"},
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["name"] == "Get Test Template"
    assert data["description"] == "A template to retrieve"
    assert "content" in data


@pytest.mark.asyncio
async def test_list_templates_by_type(client, test_token):
    # Create tenant
    tenant_response = await client.post(
        "/api/tenants",
        headers={"Authorization": f"Bearer {test_token}"},
        json={
            "name": "List Templates Test Tenant",
            "subdomain": "list-templates-test",
            "primary_contact_name": "List Templates Tester",
            "primary_contact_email": "list-templates@example.com",
        },
    )
    tenant_id = tenant_response.json()["id"]

    # Create a few templates of different types
    template_types = ["page", "email", "section"]
    for t_type in template_types:
        for i in range(2):  # 2 templates per type
            await client.post(
                "/api/templates",
                headers={"Authorization": f"Bearer {test_token}"},
                json={
                    "name": f"{t_type.capitalize()} Template {i}",
                    "description": f"A {t_type} template for testing",
                    "type": t_type,
                    "tenant_id": tenant_id,
                    "content": {
                        "html": f"<div>{t_type} template content {i}</div>",
                        "css": f".{t_type}-{i} {{ color: green; }}",
                    },
                },
            )

    # List templates by type
    for t_type in template_types:
        response = await client.get(
            f"/api/templates?type={t_type}&tenant_id={tenant_id}",
            headers={"Authorization": f"Bearer {test_token}"},
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "items" in data
        assert len(data["items"]) >= 2
        for item in data["items"]:
            assert item["type"] == t_type
