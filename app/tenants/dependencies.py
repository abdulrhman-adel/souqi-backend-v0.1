from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional, Any

from app.core.db.session import get_db
from app.auth.dependencies import get_current_active_verified_user
from app.tenants.models import Tenant
from app.tenants.services.tenant_service import TenantService
from app.tenants.services.theme_service import ThemeService
from app.tenants.repositories.tenant_repository import TenantRepository
from app.tenants.exceptions import TenantNotFoundError, UnauthorizedTenantAccessError

CurrentUser = Any  # Using Any for now; replace with your actual user type

# Services dependencies
def get_tenant_service(db: AsyncSession = Depends(get_db)) -> TenantService:
    return TenantService(db)

def get_theme_service(db: AsyncSession = Depends(get_db)) -> ThemeService:
    return ThemeService(db)

# Tenant dependencies
async def get_tenant_for_current_user(
    tenant_id: UUID,
    current_user: CurrentUser = Depends(get_current_active_verified_user),
    tenant_service: TenantService = Depends(get_tenant_service)
) -> Tenant:
    try:
        return await tenant_service.get_tenant(tenant_id, current_user)
    except TenantNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )
    except UnauthorizedTenantAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Error_Code_{SQ-105}"
        )

# Subdomain dependencies
async def get_subdomain(request: Request) -> str:
    """Get current subdomain from request"""
    return request.state.subdomain

async def get_tenant_by_subdomain(
    subdomain: str = Depends(get_subdomain),
    db: AsyncSession = Depends(get_db)
) -> Optional[Tenant]:
    """Get tenant by subdomain or return None"""
    if not subdomain:
        return None
    return await TenantRepository.get_by_subdomain(db, subdomain)


async def require_tenant_by_subdomain(
        request: Request,
        db: AsyncSession = Depends(get_db)
):
    subdomain = request.state.subdomain
    host = request.headers.get("host", "").split(':')[0]

    tenant = None

    # First try finding by subdomain
    if subdomain:
        tenant = await TenantRepository.get_by_subdomain(db, subdomain)

    # If not found, try by custom domain
    if not tenant:
        tenant = await TenantRepository.get_by_domain(db, host)

    if not tenant:
        raise HTTPException(status_code=404, detail="Error_Code_{SQ-110}")
    return tenant