from uuid import UUID
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.models import Page
from app.tenants.repositories.page_repository import PageRepository
from app.tenants.schemas import PageCreate, PageUpdate
from app.tenants.exceptions import PageNotFoundError, UnauthorizedTenantAccessError
from app.tenants.services.tenant_service import TenantService

class PageService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.tenant_service = TenantService(db)

    async def create_page(self, page_data: PageCreate, current_user: Any) -> Page:
        # Verify user has access to tenant
        await self.tenant_service.get_tenant(page_data.tenant_id, current_user)

        # If this is set as home page, unset any existing home page
        if page_data.is_home:
            await self._unset_existing_home_page(page_data.tenant_id)

        try:
            # Create page
            page = await PageRepository.create(self.db, page_data.dict())

            # Commit changes
            await self.db.commit()

            return page
        except Exception as e:
            await self.db.rollback()
            raise e

    async def get_page(self, page_id: UUID, current_user: Any) -> Page:
        page = await PageRepository.get(self.db, page_id)
        if not page:
            raise PageNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(page.tenant_id, current_user)

        return page

    async def get_tenant_pages(
        self,
        tenant_id: UUID,
        current_user: Any,
        skip: int = 0,
        limit: int = 100
    ) -> List[Page]:
        # Verify user has access to tenant
        await self.tenant_service.get_tenant(tenant_id, current_user)

        return await PageRepository.get_by_tenant(self.db, tenant_id, skip, limit)

    async def get_page_by_slug(self, tenant_id: UUID, slug: str) -> Optional[Page]:
        return await PageRepository.get_by_slug(self.db, tenant_id, slug)

    async def get_home_page(self, tenant_id: UUID) -> Optional[Page]:
        return await PageRepository.get_home_page(self.db, tenant_id)

    async def update_page(self, page_id: UUID, page_data: PageUpdate, current_user: Any) -> Page:
        # Get page and verify it exists
        page = await PageRepository.get(self.db, page_id)
        if not page:
            raise PageNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(page.tenant_id, current_user)

        # If marking as home page, unset any existing home page
        if page_data.is_home:
            await self._unset_existing_home_page(page.tenant_id, exclude_page_id=page_id)

        try:
            # Update page
            updated_page = await PageRepository.update(
                self.db,
                page_id,
                page_data.dict(exclude_unset=True)
            )

            # Commit changes
            await self.db.commit()

            return updated_page
        except Exception as e:
            await self.db.rollback()
            raise e

    async def delete_page(self, page_id: UUID, current_user: Any) -> None:
        # Get page and verify it exists
        page = await PageRepository.get(self.db, page_id)
        if not page:
            raise PageNotFoundError()

        # Verify user has access to tenant
        await self.tenant_service.get_tenant(page.tenant_id, current_user)

        try:
            # Delete page
            await PageRepository.delete(self.db, page_id)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise e

    async def _unset_existing_home_page(self, tenant_id: UUID, exclude_page_id: Optional[UUID] = None) -> None:
        """Helper method to unset existing home page for a tenant"""
        home_page = await PageRepository.get_home_page(self.db, tenant_id)
        if home_page and (not exclude_page_id or home_page.id != exclude_page_id):
            await PageRepository.update(self.db, home_page.id, {"is_home": False})