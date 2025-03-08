from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, HTTPException, status, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
import re

from app.core.db.session import get_db
from app.tenants.models import tenant_user
from app.core.errors import get_tenant_responses
from app.tenants.schemas import (
    TenantCreate, TenantUpdate, Tenant,
    ThemeCreate, ThemeUpdate, Theme, ThemeBase,
    PageCreate, PageUpdate, Page
)
from app.tenants.service import DB, CurrentUser, get_tenant_for_current_user
from app.auth.dependencies import get_current_active_verified_user
from app.tenants.crud import TenantCRUD, ThemeCRUD, PageCRUD

tenant_router = APIRouter(
    prefix="/api/tenants",
    tags=["Tenant"]
)


# Tenant endpoints
@tenant_router.post(
    "/",
    response_model=Tenant,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(["domain_exists", "subdomain_exists", "invalid_subdomain"])
)
async def create_tenant(tenant_data: TenantCreate, current_user: CurrentUser, db: AsyncSession = Depends(get_db)):
    """Create a new tenant with validation"""

    # Check if domain already exists
    existing_domain = await TenantCRUD.get_by_domain(db, tenant_data.domain)
    if existing_domain:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Error_Code_{SQ-101}"
        )

    # Check if subdomain already exists
    existing_subdomain = await TenantCRUD.get_by_subdomain(db, tenant_data.subdomain)
    if existing_subdomain:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Error_Code_{SQ-102}"
        )

    # Validate subdomain format (only lowercase letters, numbers, and hyphens)
    if not re.match(r'^[a-z0-9-]+$', tenant_data.subdomain):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Error_Code_{SQ-103}"
        )

    try:
        tenant = await TenantCRUD.create(db, tenant_data.dict())
        await db.execute(
            insert(tenant_user).values(
                tenant_id=tenant.id,
                user_id=current_user.id
            )
        )

        await db.commit()

        from sqlalchemy.orm import selectinload
        from sqlalchemy import select
        from app.tenants.models import Tenant as TenantModel

        result = await db.execute(
            select(TenantModel)
            .where(TenantModel.id == tenant.id)
            .options(
                selectinload(TenantModel.users),
                selectinload(TenantModel.themes)
            )
        )

        tenant_with_relationships = result.scalars().first()
        return tenant_with_relationships
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@tenant_router.get("/", response_model=List[Tenant])
async def get_tenants(
        current_user: CurrentUser,
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100),
        db: AsyncSession = Depends(get_db),
):
    """Get tenants for current user with explicitly loaded relationships"""
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from app.tenants.models import Tenant as TenantModel, tenant_user

    query = (
        select(TenantModel)
        .join(tenant_user)
        .where(tenant_user.c.user_id == current_user.id)
        .options(
            selectinload(TenantModel.themes),
            selectinload(TenantModel.users)
        )
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()


@tenant_router.get("/{tenant_id}", response_model=Tenant)
async def get_tenant(
        tenant_id: UUID,
        current_user: CurrentUser ,
        db: AsyncSession = Depends(get_db)
):
    """Get a specific tenant"""
    tenant = await get_tenant_for_current_user(tenant_id, current_user, db)

    # Explicitly load the relationships
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from app.tenants.models import Tenant as TenantModel

    result = await db.execute(
        select(TenantModel)
        .where(TenantModel.id == tenant.id)
        .options(
            selectinload(TenantModel.themes),
            selectinload(TenantModel.users)
        )
    )

    return result.scalars().first()


@tenant_router.put("/{tenant_id}", response_model=Tenant)
async def update_tenant(
        tenant_data: TenantUpdate,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Update tenant details"""
    updated_tenant = await TenantCRUD.update(
        db,
        tenant.id,
        tenant_data.dict(exclude_unset=True)
    )

    # Explicitly load relationships after update
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from app.tenants.models import Tenant as TenantModel

    result = await db.execute(
        select(TenantModel)
        .where(TenantModel.id == updated_tenant.id)
        .options(
            selectinload(TenantModel.themes),
            selectinload(TenantModel.users)
        )
    )

    return result.scalars().first()

@tenant_router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_tenant(
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Delete a tenant"""
    await TenantCRUD.delete(db, tenant.id)
    return None


# Theme endpoints
@tenant_router.post("/{tenant_id}/themes", response_model=Theme, status_code=status.HTTP_201_CREATED)
async def create_theme(
        tenant_id: UUID,
        theme_data: ThemeCreate,
        current_user: CurrentUser,
        db: AsyncSession = Depends(get_db)
):
    """Create a theme for a tenant"""
    # Verify tenant access
    tenant = await get_tenant_for_current_user(tenant_id, current_user, db)

    # Create theme with tenant_id from path parameter
    theme_dict = theme_data.model_dump()
    theme_dict["tenant_id"] = tenant_id

    theme = await ThemeCRUD.create(db, theme_dict)

    # Load pages separately using eager loading to avoid async issues
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from app.tenants.models import Theme as ThemeModel

    result = await db.execute(
        select(ThemeModel)
        .where(ThemeModel.id == theme.id)
        .options(selectinload(ThemeModel.pages))
    )

    theme_with_pages = result.scalars().first()
    return theme_with_pages

@tenant_router.get("/{tenant_id}/themes", response_model=List[Theme])
async def get_themes(
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100)
):
    """Get all themes for a tenant"""
    return await ThemeCRUD.list_by_tenant(db, tenant.id)


@tenant_router.get("/{tenant_id}/themes/{theme_id}", response_model=Theme)
async def get_theme(
        theme_id: UUID,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Get a specific theme"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Theme not found")
    return theme


@tenant_router.put("/{tenant_id}/themes/{theme_id}", response_model=Theme)
async def update_theme(
        theme_id: UUID,
        theme_data: ThemeUpdate,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Update a theme"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Theme not found")

    return await ThemeCRUD.update(db, theme_id, theme_data.dict(exclude_unset=True))


@tenant_router.delete("/{tenant_id}/themes/{theme_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_theme(
        theme_id: UUID,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Delete a theme"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Theme not found")

    await ThemeCRUD.delete(db, theme_id)
    return None


# Page endpoints
@tenant_router.post(
    "/{tenant_id}/themes/{theme_id}/pages",
    response_model=Page,
    status_code=status.HTTP_201_CREATED,
    responses=get_tenant_responses(["theme_not_found", "slug_exists", "invalid_slug"])
)
async def create_page(
        theme_id: UUID,
        page_data: PageCreate,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Create a page for a theme with validation"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Error_Code_{SQ-104}")

    # Check if page with this slug already exists
    existing_page = await PageCRUD.get_by_slug(db, theme_id, page_data.slug)
    if existing_page:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Error_Code_{SQ-107}"
        )

    # Validate slug format (URL-friendly)
    if not re.match(r'^[a-z0-9-]+$', page_data.slug):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Error_Code_{SQ-108}"
        )

    try:
        # Use model_dump instead of dict() for Pydantic v2 compatibility
        page_dict = page_data.model_dump() if hasattr(page_data, "model_dump") else page_data.dict()
        page_dict["theme_id"] = theme_id

        # Create page entity directly instead of using CRUD
        from app.tenants.models import Page as PageModel

        new_page = PageModel(**page_dict)
        db.add(new_page)
        await db.commit()
        await db.refresh(new_page)

        return new_page
    except Exception as e:
        await db.rollback()
        # Log the actual exception for debugging
        import logging
        logging.error(f"Failed to create page: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create page: {str(e)}"
        )


@tenant_router.get("/{tenant_id}/themes/{theme_id}/pages", response_model=List[Page])
async def get_pages(
        theme_id: UUID,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100)
):
    """Get all pages for a theme"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Error_Code_{SQ-104}")

    return await PageCRUD.get_by_theme(db, theme_id, skip, limit)


@tenant_router.get("/{tenant_id}/themes/{theme_id}/pages/{page_id}", response_model=Page)
async def get_page(
        theme_id: UUID,
        page_id: UUID,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Get a specific page"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Error_Code_{SQ-104}")

    page = await PageCRUD.get_by_id(db, page_id)
    if not page or page.theme_id != theme_id:
        raise HTTPException(status_code=404, detail="Page not found")

    return page


@tenant_router.put("/{tenant_id}/themes/{theme_id}/pages/{page_id}", response_model=Page)
async def update_page(
        theme_id: UUID,
        page_id: UUID,
        page_data: PageUpdate,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Update a page"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Theme not found")

    page = await PageCRUD.get_by_id(db, page_id)
    if not page or page.theme_id != theme_id:
        raise HTTPException(status_code=404, detail="Page not found")

    return await PageCRUD.update(db, page_id, page_data.dict(exclude_unset=True))


@tenant_router.delete("/{tenant_id}/themes/{theme_id}/pages/{page_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_page(
        theme_id: UUID,
        page_id: UUID,
        tenant: Tenant = Depends(get_tenant_for_current_user),
        db: AsyncSession = Depends(get_db)
):
    """Delete a page"""
    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(status_code=404, detail="Theme not found")

    page = await PageCRUD.get_by_id(db, page_id)
    if not page or page.theme_id != theme_id:
        raise HTTPException(status_code=404, detail="Page not found")

    await PageCRUD.delete(db, page_id)
    return None


@tenant_router.get("/by-subdomain/{subdomain}", response_model=Tenant)
async def get_tenant_by_subdomain(
        subdomain: str,
        db: AsyncSession = Depends(get_db)
):
    """Get a tenant by its subdomain - publicly accessible"""
    tenant = await TenantCRUD.get_by_subdomain(db, subdomain)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )

    return tenant


@tenant_router.get("/by-subdomain/{subdomain}/themes/{theme_id}/pages", response_model=List[Page])
async def get_pages_by_subdomain(
        subdomain: str,
        theme_id: UUID,
        db: AsyncSession = Depends(get_db),
        skip: int = Query(0, ge=0),
        limit: int = Query(100, ge=1, le=100)
):
    """Get all public pages for a theme by tenant subdomain"""
    tenant = await TenantCRUD.get_by_subdomain(db, subdomain)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )

    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )

    # Only fetch published pages for public access
    return await PageCRUD.get_published_by_theme(db, theme_id, skip, limit)


@tenant_router.get("/by-subdomain/{subdomain}/themes/{theme_id}/pages/by-slug/{slug}", response_model=Page)
async def get_page_by_subdomain_and_slug(
        subdomain: str,
        theme_id: UUID,
        slug: str,
        db: AsyncSession = Depends(get_db)
):
    """Get a specific page by slug for public display"""
    tenant = await TenantCRUD.get_by_subdomain(db, subdomain)
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )

    theme = await ThemeCRUD.get(db, theme_id)
    if not theme or theme.tenant_id != tenant.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-104}"
        )

    page = await PageCRUD.get_by_slug(db, theme_id, slug)
    if not page or not page.is_published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Error_Code_{SQ-105}"
        )

    return page




