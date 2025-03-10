from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import List, Any
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.schemas import PageCreate, PageUpdate, Page
from app.tenants.services.page_service import PageService
from app.tenants.dependencies import get_tenant_for_current_user
from app.tenants.exceptions import PageNotFoundError
from app.auth.dependencies import get_current_active_verified_user
from app.core.db.session import get_db
from app.core.errors import get_tenant_responses

router = APIRouter(prefix="/pages", tags=["Pages"])

def get_page_service(db: AsyncSession = Depends(get_db)) -> PageService:
    return PageService(db)

@router.post(
    "/",
    response_model=Page,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(["slug_exists", "invalid_slug", "unauthorized_tenant"])
)
async def create_page(
    page_data: PageCreate,
    current_user: Any = Depends(get_current_active_verified_user),
    page_service: PageService = Depends(get_page_service)
):
    """Create a new page"""
    return await page_service.create_page(page_data, current_user)

@router.get("/tenant/{tenant_id}", response_model=List[Page],  responses=get_tenant_responses(["tenant_not_found", "unauthorized_tenant"]))
async def get_tenant_pages(
    tenant_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    page_service: PageService = Depends(get_page_service),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    """Get pages for a specific tenant"""
    return await page_service.get_tenant_pages(tenant_id, current_user, skip, limit)

@router.get("/{page_id}", response_model=Page, responses=get_tenant_responses(["page_not_found", "unauthorized_tenant"]))
async def get_page(
    page_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    page_service: PageService = Depends(get_page_service)
):
    """Get a specific page"""
    try:
        return await page_service.get_page(page_id, current_user)
    except PageNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-107}"
        )

@router.put("/{page_id}", response_model=Page, responses=get_tenant_responses(["page_not_found", "slug_exists", "invalid_slug", "unauthorized_tenant"]))
async def update_page(
    page_data: PageUpdate,
    page_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    page_service: PageService = Depends(get_page_service)
):
    """Update page details"""
    try:
        return await page_service.update_page(page_id, page_data, current_user)
    except PageNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-107}"
        )

@router.delete("/{page_id}", status_code=status.HTTP_204_NO_CONTENT, responses=get_tenant_responses(["page_not_found", "unauthorized_tenant"]))
async def delete_page(
    page_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    page_service: PageService = Depends(get_page_service)
):
    """Delete a page"""
    try:
        await page_service.delete_page(page_id, current_user)
        return None
    except PageNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-107}"
        )