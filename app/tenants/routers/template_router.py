from typing import Any, List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_active_verified_user
from app.core.db.session import get_db
from app.core.errors import get_tenant_responses
from app.tenants.exceptions import TemplateNotFoundError, UnauthorizedTenantAccessError
from app.tenants.schemas import Template, TemplateCreate, TemplateUpdate
from app.tenants.services.template_service import TemplateService

router = APIRouter(prefix="/templates", tags=["Templates"])


def get_template_service(db: AsyncSession = Depends(get_db)) -> TemplateService:
    return TemplateService(db)


@router.post(
    "/",
    response_model=Template,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(["unauthorized_tenant"]),
)
async def create_template(
    template_data: TemplateCreate,
    current_user: Any = Depends(get_current_active_verified_user),
    template_service: TemplateService = Depends(get_template_service),
):
    """Create a new template"""
    try:
        return await template_service.create_template(template_data, current_user)
    except UnauthorizedTenantAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Error_Code_{SQ-104}"
        )


@router.get(
    "/",
    response_model=List[Template],
    responses=get_tenant_responses(["unauthorized_tenant"]),
)
async def get_templates(
    tenant_id: Optional[UUID] = None,
    type: Optional[str] = None,
    include_system: bool = Query(True, description="Include system templates"),
    current_user: Any = Depends(get_current_active_verified_user),
    template_service: TemplateService = Depends(get_template_service),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    """Get templates with optional filtering"""
    try:
        return await template_service.get_templates(
            current_user, tenant_id, type, include_system, skip, limit
        )
    except UnauthorizedTenantAccessError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Error_Code_{SQ-104}"
        )


@router.get(
    "/{template_id}",
    response_model=Template,
    responses=get_tenant_responses(["template_not_found", "unauthorized_tenant"]),
)
async def get_template(
    template_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    template_service: TemplateService = Depends(get_template_service),
):
    """Get a specific template"""
    try:
        return await template_service.get_template(template_id, current_user)
    except TemplateNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-110}"
        )
    except UnauthorizedTenantAccessError as e:
        error_msg = "Error_Code_{SQ-104}: " + str(e)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=error_msg)


@router.put(
    "/{template_id}",
    response_model=Template,
    responses=get_tenant_responses(
        [
            "template_not_found",
            "unauthorized_tenant",
        ]
    ),
)
async def update_template(
    template_data: TemplateUpdate,
    template_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    template_service: TemplateService = Depends(get_template_service),
):
    """Update template details"""
    try:
        return await template_service.update_template(
            template_id, template_data, current_user
        )
    except TemplateNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-110}"
        )
    except UnauthorizedTenantAccessError as e:
        # Use string concatenation instead of f-string to avoid the SQ name error
        error_msg = "Error_Code_{SQ-104}: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=error_msg,
        )


@router.delete(
    "/{template_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=get_tenant_responses(["template_not_found", "unauthorized_tenant"]),
)
async def delete_template(
    template_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    template_service: TemplateService = Depends(get_template_service),
):
    """Delete a template"""
    try:
        await template_service.delete_template(template_id, current_user)
        return None
    except TemplateNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Error_Code_{SQ-110}"
        )
    except UnauthorizedTenantAccessError as e:
        # Use string concatenation instead of f-string to avoid the SQ name error
        error_msg = "Error_Code_{SQ-104}: " + str(e)
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=error_msg,
        )
