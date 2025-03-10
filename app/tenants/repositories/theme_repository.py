from uuid import UUID
from typing import Dict, List, Optional, Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.models import Theme

class ThemeRepository:
    @staticmethod
    async def create(db: AsyncSession, data: Dict[str, Any]) -> Theme:
        theme = Theme(**data)
        db.add(theme)
        await db.flush()
        return theme

    @staticmethod
    async def get(db: AsyncSession, theme_id: UUID) -> Optional[Theme]:
        result = await db.execute(
            select(Theme).where(Theme.id == theme_id)
        )
        return result.scalars().first()

    @staticmethod
    async def get_by_tenant(db: AsyncSession, tenant_id: UUID) -> List[Theme]:
        result = await db.execute(
            select(Theme).filter(Theme.tenant_id == tenant_id)
        )
        return result.scalars().all()

    @staticmethod
    async def update(db: AsyncSession, theme_id: UUID, data: Dict[str, Any]) -> Optional[Theme]:
        theme = await ThemeRepository.get(db, theme_id)
        if not theme:
            return None

        for key, value in data.items():
            setattr(theme, key, value)

        await db.flush()
        return theme

    @staticmethod
    async def delete(db: AsyncSession, theme_id: UUID) -> bool:
        theme = await ThemeRepository.get(db, theme_id)
        if not theme:
            return False

        await db.delete(theme)
        await db.flush()
        return True