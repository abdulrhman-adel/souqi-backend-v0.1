from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.auth.dependencies import get_current_active_verified_user
from app.core.errors import get_tenant_responses
from app.tenants.dependencies import get_theme_service
from app.tenants.exceptions import ThemeNotFoundError
from app.tenants.schemas import Theme, ThemeCreate, ThemeUpdate
from app.tenants.services.theme_service import ThemeService

router = APIRouter(prefix="/themes", tags=["Themes"])


@router.post(
    "/",
    response_model=Theme,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(["theme_exists", "unauthorized_tenant"]),
)
async def create_theme(
    theme_data: ThemeCreate,
    current_user: Any = Depends(get_current_active_verified_user),
    theme_service: ThemeService = Depends(get_theme_service),
):
    """Create a new theme"""
    return await theme_service.create_theme(theme_data, current_user)


@router.get(
    "/{tenant_id}/themes",
    response_model=List[Theme],
    responses=get_tenant_responses(["tenant_not_found", "unauthorized_tenant"]),
)
async def get_tenant_themes(
    tenant_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    theme_service: ThemeService = Depends(get_theme_service),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    """Get themes for a specific tenant"""
    return await theme_service.get_tenant_themes(tenant_id, current_user)


@router.get(
    "/{theme_id}",
    response_model=Theme,
    responses=get_tenant_responses(["theme_not_found", "unauthorized_tenant"]),
)
async def get_theme(
    theme_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    theme_service: ThemeService = Depends(get_theme_service),
):
    """Get a specific theme"""
    try:
        return await theme_service.get_theme(theme_id, current_user)
    except ThemeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-106}"
        )


@router.put(
    "/{theme_id}",
    response_model=Theme,
    responses=get_tenant_responses(
        ["theme_not_found", "theme_exists", "unauthorized_tenant"]
    ),
)
async def update_theme(
    theme_data: ThemeUpdate,
    theme_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    theme_service: ThemeService = Depends(get_theme_service),
):
    """Update theme details"""
    try:
        return await theme_service.update_theme(theme_id, theme_data, current_user)
    except ThemeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-106}"
        )


@router.delete(
    "/{theme_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=get_tenant_responses(["theme_not_found", "unauthorized_tenant"]),
)
async def delete_theme(
    theme_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    theme_service: ThemeService = Depends(get_theme_service),
):
    """Delete a theme"""
    try:
        await theme_service.delete_theme(theme_id, current_user)
        return None
    except ThemeNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-106}"
        )
