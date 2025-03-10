from uuid import UUID
from typing import Dict, List, Optional, Any
from sqlalchemy import select, insert
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.tenants.models import Tenant, tenant_user

class TenantRepository:
    @staticmethod
    async def create(db: AsyncSession, tenant_dict: Dict[str, Any]) -> Tenant:
        tenant = Tenant(**tenant_dict)
        db.add(tenant)
        await db.commit()
        return tenant

    @staticmethod
    async def get(db: AsyncSession, tenant_id: UUID) -> Optional[Tenant]:
        result = await db.execute(
            select(Tenant)
            .where(Tenant.id == tenant_id)
            .options(
                selectinload(Tenant.themes),
                selectinload(Tenant.users)
            )
        )
        return result.scalars().first()

    @staticmethod
    async def get_by_domain(db: AsyncSession, domain: str) -> Optional[Tenant]:
        result = await db.execute(
            select(Tenant)
            .where(Tenant.domain == domain)
            .options(   # see if we should use selectinload or joinedload
                selectinload(Tenant.themes),
                selectinload(Tenant.users)
            )
        )
        return result.scalars().first()

    @staticmethod
    async def get_by_subdomain(db: AsyncSession, subdomain: str) -> Optional[Tenant]:
        result = await db.execute(
            select(Tenant)
            .where(Tenant.subdomain == subdomain)
            .options(
                selectinload(Tenant.themes),
                selectinload(Tenant.users)
            )
        )
        return result.scalars().first()

    @staticmethod
    async def get_by_user_id(
            db: AsyncSession,
            user_id: UUID,
            skip: int = 0,
            limit: int = 100
    ) -> List[Tenant]:
        result = await db.execute(
            select(Tenant)
            .join(tenant_user)
            .where(tenant_user.c.user_id == user_id)
            .options(
                selectinload(Tenant.themes),
                selectinload(Tenant.users)
            )
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def update(db: AsyncSession, tenant_id: UUID, data: Dict[str, Any]) -> Optional[Tenant]:
        tenant = await TenantRepository.get(db, tenant_id)
        if not tenant:
            return None

        for key, value in data.items():
            setattr(tenant, key, value)

        await db.flush()
        return tenant

    @staticmethod
    async def delete(db: AsyncSession, tenant_id: UUID) -> bool:
        tenant = await TenantRepository.get(db, tenant_id)
        if not tenant:
            return False

        await db.delete(tenant)
        await db.flush()
        return True

    @staticmethod
    async def add_user_to_tenant(db: AsyncSession, tenant_id: UUID, user_id: UUID) -> bool:
        await db.execute(
            insert(tenant_user).values(
                tenant_id=tenant_id,
                user_id=user_id # add roles
            )
        )
        await db.flush()
        return True