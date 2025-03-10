from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy import select, update, delete, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.tenants.models import Theme as ThemeModel, Page as PageModel
from app.tenants.schemas import ThemeCreate, ThemeUpdate


from app.tenants.models import Tenant, Theme, Page, tenant_user
from app.core.db.transaction import Transaction


class TenantCRUD:
    @staticmethod
    async def get_by_id(db: AsyncSession, tenant_id: UUID) -> Optional[Tenant]:
        result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
        return result.scalars().first()

    @staticmethod
    async def get_by_domain(db: AsyncSession, domain: str) -> Optional[Tenant]:
        result = await db.execute(select(Tenant).where(Tenant.domain == domain))
        return result.scalars().first()

    @staticmethod
    async def get_by_subdomain(db: AsyncSession, subdomain: str) -> Optional[Tenant]:
        result = await db.execute(
            select(Tenant)
            .where(Tenant.subdomain == subdomain, Tenant.is_active == True)
        )
        return result.scalars().first()

    @staticmethod
    async def get_all(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Tenant]:
        result = await db.execute(select(Tenant).offset(skip).limit(limit))
        return result.scalars().all()

    @staticmethod
    @Transaction()
    async def create(db: AsyncSession, tenant_data: Dict[str, Any]) -> Tenant:
        tenant = Tenant(**tenant_data)
        db.add(tenant)
        await db.flush()
        return tenant

    @staticmethod
    @Transaction()
    async def update(db: AsyncSession, tenant_id: UUID, tenant_data: Dict[str, Any]) -> Optional[Tenant]:
        await db.execute(
            update(Tenant)
            .where(Tenant.id == tenant_id)
            .values(**tenant_data)
        )
        return await TenantCRUD.get_by_id(db, tenant_id)

    @staticmethod
    @Transaction()
    async def delete(db: AsyncSession, tenant_id: UUID) -> bool:
        """Delete a tenant and all its related data"""
        # First delete related themes and their pages
        themes = await db.execute(select(Theme).where(Theme.tenant_id == tenant_id))
        for theme in themes.scalars():
            # Delete pages for each theme
            await db.execute(delete(Page).where(Page.theme_id == theme.id))
            # Delete the theme
            await db.execute(delete(Theme).where(Theme.id == theme.id))

        # Delete tenant-user associations
        await db.execute(delete(tenant_user).where(tenant_user.c.tenant_id == tenant_id))

        # Finally delete the tenant
        result = await db.execute(delete(Tenant).where(Tenant.id == tenant_id))
        return result.rowcount > 0


class ThemeCRUD:
    @staticmethod
    async def create(db: AsyncSession, theme_data: dict):
        """Create a new theme with safe handling of relationships"""
        new_theme = ThemeModel(**theme_data)
        db.add(new_theme)
        await db.commit()
        await db.refresh(new_theme)
        return new_theme

    @staticmethod
    async def get(db: AsyncSession, theme_id: UUID):
        """Get a theme with eager loading of pages"""
        result = await db.execute(
            select(ThemeModel)
            .where(ThemeModel.id == theme_id)
            .options(selectinload(ThemeModel.pages))
        )
        return result.scalars().first()

    @staticmethod
    async def list_by_tenant(db: AsyncSession, tenant_id: UUID):
        """List themes for a tenant with eager loading of pages"""
        result = await db.execute(
            select(ThemeModel)
            .where(ThemeModel.tenant_id == tenant_id)
            .options(selectinload(ThemeModel.pages))
        )
        return result.scalars().all()

    @staticmethod
    async def update(db: AsyncSession, theme_id: UUID, theme_data: dict):
        """Update a theme"""
        result = await db.execute(
            select(ThemeModel).where(ThemeModel.id == theme_id)
        )
        theme = result.scalars().first()
        if not theme:
            return None

        for key, value in theme_data.items():
            if hasattr(theme, key) and value is not None:
                setattr(theme, key, value)

        await db.commit()
        await db.refresh(theme)
        return theme

    @staticmethod
    async def delete(db: AsyncSession, theme_id: UUID):
        """Delete a theme"""
        result = await db.execute(
            select(ThemeModel).where(ThemeModel.id == theme_id)
        )
        theme = result.scalars().first()
        if not theme:
            return False

        await db.delete(theme)
        await db.commit()
        return True

class PageCRUD:
    @staticmethod
    async def get_by_id(db: AsyncSession, page_id: UUID) -> Optional[Page]:
        """Get a theme with eager loading of pages"""
        result = await db.execute(
            select(Page)
            .where(Page.id == page_id)
        )
        return result.scalars().first()


    @staticmethod
    async def get_by_theme(db: AsyncSession, theme_id: UUID, skip: int = 0, limit: int = 100) -> List[Page]:
        result = await db.execute(
            select(Page)
            .where(Page.theme_id == theme_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def get_by_slug(db: AsyncSession, theme_id: UUID, slug: str) -> Optional[Page]:
        result = await db.execute(
            select(Page)
            .where(Page.theme_id == theme_id, Page.slug == slug)
        )
        return result.scalars().first()

    @staticmethod
    @Transaction()
    async def create(db: AsyncSession, page_data: Dict[str, Any]) -> Page:
        page = Page(**page_data)
        db.add(page)
        await db.flush()
        return page

    @staticmethod
    @Transaction()
    async def update(db: AsyncSession, page_id: UUID, page_data: Dict[str, Any]) -> Optional[Page]:
        await db.execute(
            update(Page)
            .where(Page.id == page_id)
            .values(**page_data)
        )
        return await PageCRUD.get_by_id(db, page_id)

    @staticmethod
    @Transaction()
    async def delete(db: AsyncSession, page_id: UUID) -> bool:
        result = await db.execute(delete(Page).where(Page.id == page_id))
        return result.rowcount > 0

    @staticmethod
    async def get_published_by_theme(db: AsyncSession, theme_id: UUID, skip: int = 0, limit: int = 100) -> List[Page]:
        """Get all published pages for a theme"""
        query = select(Page).where(and_(
            Page.theme_id == theme_id,
            Page.is_published == True
        )).offset(skip).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()