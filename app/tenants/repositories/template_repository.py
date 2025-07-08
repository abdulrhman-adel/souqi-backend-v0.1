from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.models import Template


class TemplateRepository:
    @staticmethod
    async def create(db: AsyncSession, template_data: Dict[str, Any]) -> Template:
        """Create a new template"""
        template = Template(**template_data)
        db.add(template)
        await db.flush()
        return template

    @staticmethod
    async def get(db: AsyncSession, template_id: UUID) -> Optional[Template]:
        """Get a template by ID"""
        result = await db.execute(select(Template).where(Template.id == template_id))
        return result.scalars().first()

    @staticmethod
    async def get_all(
        db: AsyncSession,
        tenant_id: Optional[UUID] = None,
        type: Optional[str] = None,
        include_system: bool = True,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Template]:
        """Get all templates with optional filtering"""
        query = select(Template)

        # Filter conditions
        conditions = []

        # Include system templates and/or tenant-specific templates
        if tenant_id is not None:
            if include_system:
                # Get both system templates and tenant-specific templates
                conditions.append(
                    (Template.tenant_id == tenant_id) | (Template.is_system is True)
                )
            else:
                # Get only tenant-specific templates
                conditions.append(Template.tenant_id == tenant_id)
        elif not include_system:
            # Exclude system templates if specifically requested
            conditions.append(Template.is_system is False)

        # Filter by type if specified
        if type is not None:
            conditions.append(Template.type == type)

        # Apply all conditions
        if conditions:
            for condition in conditions:
                query = query.where(condition)

        # Apply pagination
        query = query.offset(skip).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def update(
        db: AsyncSession, template_id: UUID, template_data: Dict[str, Any]
    ) -> Template:
        """Update a template"""
        result = await db.execute(select(Template).where(Template.id == template_id))
        template = result.scalars().first()

        if template:
            for key, value in template_data.items():
                setattr(template, key, value)
            await db.flush()

        return template

    @staticmethod
    async def delete(db: AsyncSession, template_id: UUID) -> None:
        """Delete a template"""
        template = await TemplateRepository.get(db, template_id)
        if template:
            await db.delete(template)
