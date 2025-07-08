from typing import Any, List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.exceptions import TemplateNotFoundError, UnauthorizedTenantAccessError
from app.tenants.models import Template
from app.tenants.repositories.template_repository import TemplateRepository
from app.tenants.schemas import TemplateCreate, TemplateUpdate
from app.tenants.services.tenant_service import TenantService


class TemplateService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = TemplateRepository()
        self.tenant_service = TenantService(db)

    async def create_template(
        self, template_data: TemplateCreate, current_user: Any
    ) -> Template:
        """Create a new template"""
        # Check if the user has access to the tenant
        if template_data.tenant_id:
            tenant = await self.tenant_service.get_tenant_by_id(
                tenant_id=template_data.tenant_id, current_user=current_user
            )
            if not tenant:
                raise UnauthorizedTenantAccessError(
                    f"User does not have access to tenant {template_data.tenant_id}"
                )

        # Create template
        template = await self.repository.create(
            self.db, template_data.dict(exclude_unset=True)
        )
        await self.db.commit()
        return template

    async def get_template(self, template_id: UUID, current_user: Any) -> Template:
        """Get a specific template"""
        template = await self.repository.get(self.db, template_id)
        if not template:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")

        # Check if user has access to this template's tenant
        if template.tenant_id:
            tenant = await self.tenant_service.get_tenant_by_id(
                tenant_id=template.tenant_id, current_user=current_user
            )
            if not tenant and not template.is_system:
                raise UnauthorizedTenantAccessError(
                    f"User does not have access to tenant {template.tenant_id}"
                )

        return template

    async def get_templates(
        self,
        current_user: Any,
        tenant_id: Optional[UUID] = None,
        type: Optional[str] = None,
        include_system: bool = True,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Template]:
        """Get templates with optional filtering"""
        # If a tenant_id is specified, verify the user has access to it
        if tenant_id:
            tenant = await self.tenant_service.get_tenant_by_id(
                tenant_id=tenant_id, current_user=current_user
            )
            if not tenant:
                raise UnauthorizedTenantAccessError(
                    f"User does not have access to tenant {tenant_id}"
                )

        # Get templates
        templates = await self.repository.get_all(
            self.db,
            tenant_id=tenant_id,
            type=type,
            include_system=include_system,
            skip=skip,
            limit=limit,
        )
        return templates

    async def update_template(
        self, template_id: UUID, template_data: TemplateUpdate, current_user: Any
    ) -> Template:
        """Update a template"""
        # Check if template exists
        template = await self.get_template(template_id, current_user)
        if not template:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")

        # Update template
        updated_template = await self.repository.update(
            self.db, template_id, template_data.dict(exclude_unset=True)
        )
        await self.db.commit()
        return updated_template

    async def delete_template(self, template_id: UUID, current_user: Any) -> None:
        """Delete a template"""
        # Check if template exists and user has access
        template = await self.get_template(template_id, current_user)
        if not template:
            raise TemplateNotFoundError(f"Template with ID {template_id} not found")

        # Delete template
        await self.repository.delete(self.db, template_id)
        await self.db.commit()
