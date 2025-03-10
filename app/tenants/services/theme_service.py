from uuid import UUID
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.models import Theme
from app.tenants.repositories.theme_repository import ThemeRepository
from app.tenants.schemas import ThemeCreate, ThemeUpdate
from app.tenants.exceptions import ThemeNotFoundError, UnauthorizedTenantAccessError
from app.tenants.services.tenant_service import TenantService

class ThemeService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.tenant_service = TenantService(db)

    async def create_theme(self, theme_data: ThemeCreate, current_user: Any) -> Theme:
        # Verify user has access to tenant
        await self.tenant_service.get_tenant(theme_data.tenant_id, current_user)

        try:
            # Create theme
            theme = await ThemeRepository.create(self.db, theme_data.dict())

            # Commit changes
            await self.db.commit()

            return theme
        except Exception as e:
            await self.db.rollback()
            raise e

    async def get_theme(self, theme_id: UUID, current_user: Any) -> Theme:
        theme = await ThemeRepository.get(self.db, theme_id)
        if not theme:
            raise ThemeNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(theme.tenant_id, current_user)

        return theme

    async def get_tenant_themes(self, tenant_id: UUID, current_user: Any) -> List[Theme]:
        # Verify user has access to tenant
        await self.tenant_service.get_tenant(tenant_id, current_user)

        return await ThemeRepository.get_by_tenant(self.db, tenant_id)

    async def update_theme(self, theme_id: UUID, theme_data: ThemeUpdate, current_user: Any) -> Theme:
        # Get theme and verify it exists
        theme = await ThemeRepository.get(self.db, theme_id)
        if not theme:
            raise ThemeNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(theme.tenant_id, current_user)

        try:
            # Update theme
            updated_theme = await ThemeRepository.update(
                self.db,
                theme_id,
                theme_data.dict(exclude_unset=True)
            )

            # Commit changes
            await self.db.commit()

            return updated_theme
        except Exception as e:
            await self.db.rollback()
            raise e

    async def delete_theme(self, theme_id: UUID, current_user: Any) -> None:
        # Get theme and verify it exists
        theme = await ThemeRepository.get(self.db, theme_id)
        if not theme:
            raise ThemeNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(theme.tenant_id, current_user)

        try:
            # Delete theme
            await ThemeRepository.delete(self.db, theme_id)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise e