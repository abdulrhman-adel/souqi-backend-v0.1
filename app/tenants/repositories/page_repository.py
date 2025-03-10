from uuid import UUID
from typing import Dict, List, Optional, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.models import Page

class PageRepository:
    @staticmethod
    async def create(db: AsyncSession, data: Dict[str, Any]) -> Page:
        page = Page(**data)
        db.add(page)
        await db.flush()
        return page

    @staticmethod
    async def get(db: AsyncSession, page_id: UUID) -> Optional[Page]:
        result = await db.execute(
            select(Page).where(Page.id == page_id)
        )
        return result.scalars().first()

    @staticmethod
    async def get_by_tenant(
        db: AsyncSession,
        tenant_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Page]:
        result = await db.execute(
            select(Page)
            .filter(Page.tenant_id == tenant_id)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def get_by_slug(db: AsyncSession, tenant_id: UUID, slug: str) -> Optional[Page]:
        result = await db.execute(
            select(Page).where(
                Page.tenant_id == tenant_id,
                Page.slug == slug
            )
        )
        return result.scalars().first()

    @staticmethod
    async def get_home_page(db: AsyncSession, tenant_id: UUID) -> Optional[Page]:
        result = await db.execute(
            select(Page).where(
                Page.tenant_id == tenant_id,
                Page.is_home == True
            )
        )
        return result.scalars().first()

    @staticmethod
    async def update(db: AsyncSession, page_id: UUID, data: Dict[str, Any]) -> Optional[Page]:
        page = await PageRepository.get(db, page_id)
        if not page:
            return None

        for key, value in data.items():
            setattr(page, key, value)

        await db.flush()
        return page

    @staticmethod
    async def delete(db: AsyncSession, page_id: UUID) -> bool:
        page = await PageRepository.get(db, page_id)
        if not page:
            return False

        await db.delete(page)
        await db.flush()
        return True