# tests/test_theme_service.py
import pytest
from uuid import UUID, uuid4
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.services.theme_service import ThemeService
from app.tenants.services.tenant_service import TenantService
from app.tenants.schemas import ThemeCreate, TenantCreate

@pytest.mark.asyncio
async def test_create_theme(db_session: AsyncSession, test_user):
    # Create a tenant first
    tenant_service = TenantService(db_session)
    tenant_data = TenantCreate(
        name="Theme Test",
        subdomain="themetest",
    )
    tenant = await tenant_service.create_tenant(tenant_data, test_user)

    # Create theme
    theme_service = ThemeService(db_session)
    theme_data = ThemeCreate(
        name="Test Theme",
        tenant_id=tenant.id,
        settings={"font": "Arial"},
        configuration={"layout": "default"}
    )

    theme = await theme_service.create_theme(theme_data, test_user)

    # Assert
    assert theme.name == "Test Theme"
    assert theme.tenant_id == tenant.id