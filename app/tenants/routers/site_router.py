from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import  Request
from app.core.db.session import get_db
from app.tenants.dependencies import require_tenant_by_subdomain
from app.tenants.models import Tenant
from app.tenants.services.page_service import PageService
from app.core.errors import get_tenant_responses

router = APIRouter(prefix="/sites", tags=["Site"])

@router.get("/", responses=get_tenant_responses(["tenant_not_found", "site_config_not_found"]))
async def get_site_home(
    request: Request,
    tenant: Tenant = Depends(require_tenant_by_subdomain),
    db: AsyncSession = Depends(get_db),
):
    """Get home page for the current subdomain site"""
    print(f"Host header: {request.headers.get('host')}")

    page_service = PageService(db)
    home_page = await page_service.get_home_page(tenant.id)

    return {
        "site": tenant.name,
        "theme": tenant.active_theme.name if tenant.active_theme else None,
        "page": home_page
    }

@router.get("/{page_slug}", responses=get_tenant_responses(["tenant_not_found", "page_not_found"]))
async def get_site_page(
    page_slug: str = Path(..., description="Page slug"),
    tenant: Tenant = Depends(require_tenant_by_subdomain),
    db: AsyncSession = Depends(get_db),
):
    """Get a specific page for the current subdomain site"""
    page_service = PageService(db)
    page = await page_service.get_page_by_slug(tenant.id, page_slug)

    if not page:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-105}"
        )

    return {
        "site": tenant.name,
        "theme": tenant.active_theme.name if tenant.active_theme else None,
        "page": page
    }