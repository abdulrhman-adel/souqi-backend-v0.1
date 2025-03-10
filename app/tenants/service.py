from typing import Annotated
from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID

from app.core.db.session import get_db
from app.auth.dependencies import get_current_active_verified_user
from app.users.models import User
from app.tenants.models import Tenant
from app.tenants.crud import TenantCRUD

DB = Annotated[AsyncSession, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_active_verified_user)]


async def get_tenant_by_id(tenant_id: str, db: DB) -> Tenant:
    tenant = await TenantCRUD.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(
            status_code=404, detail="Error_Code_{SQ-014)"   # Tenant not found
        )
    return tenant


async def get_tenant_for_current_user(
        tenant_id: UUID,
        current_user: CurrentUser,
        db: AsyncSession = Depends(get_db),
):
    """Get tenant by ID and verify current user has access"""
    # First get the tenant
    tenant = await TenantCRUD.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")

    # Then check if user has access using explicit query instead of relationship
    from sqlalchemy import select
    from app.tenants.models import tenant_user

    query = (
        select(tenant_user.c.tenant_id)
        .where(
            tenant_user.c.tenant_id == tenant_id,
            tenant_user.c.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    if result.first() is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this tenant"
        )

    return tenant