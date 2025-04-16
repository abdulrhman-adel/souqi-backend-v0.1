from typing import Any, List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.auth.dependencies import get_current_active_verified_user
from app.core.errors import get_tenant_responses
from app.tenants.dependencies import get_tenant_for_current_user, get_tenant_service
from app.tenants.exceptions import (
    DomainExistsError,
    InvalidSubdomainError,
    SubdomainExistsError,
)
from app.tenants.schemas import Tenant, TenantCreate, TenantUpdate
from app.tenants.services.tenant_service import TenantService

router = APIRouter(prefix="/tenants", tags=["Tenants"])


@router.post(
    "/",
    response_model=Tenant,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(
        ["domain_exists", "subdomain_exists", "invalid_subdomain"]
    ),
)
async def create_tenant(
    tenant_data: TenantCreate,
    current_user: Any = Depends(get_current_active_verified_user),
    tenant_service: TenantService = Depends(get_tenant_service),
):
    """Create a new tenant with validation"""
    try:
        return await tenant_service.create_tenant(tenant_data, current_user)
    except DomainExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Error_Code_{SQ-101}"
        )
    except SubdomainExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Error_Code_{SQ-102}"
        )
    except InvalidSubdomainError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Error_Code_{SQ-103}",
        )


@router.get(
    "/",
    response_model=List[Tenant],
    responses=get_tenant_responses(["unauthorized_tenant"]),
)
async def get_tenants(
    current_user: Any = Depends(get_current_active_verified_user),
    tenant_service: TenantService = Depends(get_tenant_service),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
):
    """Get tenants for current user"""
    return await tenant_service.get_user_tenants(current_user, skip, limit)


@router.get(
    "/{tenant_id}",
    response_model=Tenant,
    responses=get_tenant_responses(["tenant_not_found", "unauthorized_tenant"]),
)
async def get_tenant(tenant: Tenant = Depends(get_tenant_for_current_user)):
    """Get a specific tenant"""
    return tenant


@router.put(
    "/{tenant_id}",
    response_model=Tenant,
    responses=get_tenant_responses(
        [
            "tenant_not_found",
            "domain_exists",
            "subdomain_exists",
            "invalid_subdomain",
            "unauthorized_tenant",
        ]
    ),
)
async def update_tenant(
    tenant_data: TenantUpdate,
    tenant_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    tenant_service: TenantService = Depends(get_tenant_service),
):
    """Update tenant details"""
    try:
        return await tenant_service.update_tenant(tenant_id, tenant_data, current_user)
    except DomainExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Error_Code_{SQ-101}"
        )
    except SubdomainExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Error_Code_{SQ-102}"
        )
    except InvalidSubdomainError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Error_Code_{SQ-103}",
        )


@router.delete(
    "/{tenant_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=get_tenant_responses(
        ["tenant_not_found", "tenant_deletion_blocked", "unauthorized_tenant"]
    ),
)
async def delete_tenant(
    tenant_id: UUID,
    current_user: Any = Depends(get_current_active_verified_user),
    tenant_service: TenantService = Depends(get_tenant_service),
):
    """Delete a tenant"""
    await tenant_service.delete_tenant(tenant_id, current_user)
    return None
