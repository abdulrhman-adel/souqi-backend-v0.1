import pytest
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.repositories.tenant_repository import TenantRepository
from app.tenants.models import Tenant

@pytest.mark.asyncio
async def test_create_tenant(db_session: AsyncSession):
    # Arrange
    tenant_data = {
        "name": "Test Tenant",
        "description": "Test Description",
        "domain": "test.com",
        "subdomain": "test",
        "settings": {"color": "blue"}
    }

    # Act
    tenant = await TenantRepository.create(db_session, tenant_data)
    await db_session.commit()

    # Assert
    assert tenant.id is not None
    assert tenant.name == "Test Tenant"
    assert tenant.subdomain == "test"

@pytest.mark.asyncio
async def test_get_by_subdomain(db_session: AsyncSession):
    # Arrange
    tenant_data = {
        "name": "Subdomain Test",
        "subdomain": "subtest",
        "settings": {}
    }
    tenant = await TenantRepository.create(db_session, tenant_data)
    await db_session.commit()

    # Act
    found_tenant = await TenantRepository.get_by_subdomain(db_session, "subtest")

    # Assert
    assert found_tenant is not None
    assert found_tenant.id == tenant.id