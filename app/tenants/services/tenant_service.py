import re
from typing import Any, List
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.tenants.exceptions import (
    DomainExistsError,
    InvalidSubdomainError,
    SubdomainExistsError,
    TenantNotFoundError,
    UnauthorizedTenantAccessError,
)
from app.tenants.models import Tenant
from app.tenants.repositories.tenant_repository import TenantRepository
from app.tenants.schemas import TenantCreate, TenantUpdate


class TenantService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_tenant(
        self, tenant_data: TenantCreate, current_user: Any
    ) -> Tenant:
        # Check if domain already exists
        existing_domain = await TenantRepository.get_by_domain(
            self.db, tenant_data.domain
        )
        if existing_domain:
            raise DomainExistsError()

        # Check if subdomain already exists
        existing_subdomain = await TenantRepository.get_by_subdomain(
            self.db, tenant_data.subdomain
        )
        if existing_subdomain:
            raise SubdomainExistsError()

        # Validate subdomain format (only lowercase letters, numbers, and hyphens)
        if not re.match(r"^[a-z0-9-]+$", tenant_data.subdomain):
            raise InvalidSubdomainError()

        try:
            # Create tenant
            tenant = await TenantRepository.create(self.db, tenant_data.dict())

            # Add current user to tenant
            await TenantRepository.add_user_to_tenant(
                self.db, tenant.id, current_user.id
            )

            # Commit changes
            await self.db.commit()

            # Get tenant with loaded relationships
            return await TenantRepository.get(self.db, tenant.id)

        except Exception as e:
            await self.db.rollback()
            raise e

    async def get_tenant(self, tenant_id: UUID, current_user: Any) -> Tenant:
        tenant = await TenantRepository.get(self.db, tenant_id)
        if not tenant:
            raise TenantNotFoundError()

        # Check if user has access to tenant
        if current_user.id not in [user.id for user in tenant.users]:
            raise UnauthorizedTenantAccessError()

        return tenant

    async def get_user_tenants(
        self, current_user: Any, skip: int = 0, limit: int = 100
    ) -> List[Tenant]:
        return await TenantRepository.get_by_user_id(
            self.db, current_user.id, skip, limit
        )

    async def update_tenant(
        self, tenant_id: UUID, tenant_data: TenantUpdate, current_user: Any
    ) -> Tenant:
        # Verify access
        await self.get_tenant(tenant_id, current_user)

        # If updating domain, check if new domain already exists
        if tenant_data.domain is not None:
            existing_domain = await TenantRepository.get_by_domain(
                self.db, tenant_data.domain
            )
            if existing_domain and existing_domain.id != tenant_id:
                raise DomainExistsError()

        # If updating subdomain, check if new subdomain already exists
        if tenant_data.subdomain is not None:
            # Validate subdomain format
            if not re.match(r"^[a-z0-9-]+$", tenant_data.subdomain):
                raise InvalidSubdomainError()

            existing_subdomain = await TenantRepository.get_by_subdomain(
                self.db, tenant_data.subdomain
            )
            if existing_subdomain and existing_subdomain.id != tenant_id:
                raise SubdomainExistsError()

        try:
            # Update tenant
            await TenantRepository.update(
                self.db, tenant_id, tenant_data.dict(exclude_unset=True)
            )

            # Commit changes
            await self.db.commit()

            return await TenantRepository.get(self.db, tenant_id)
        except Exception as e:
            await self.db.rollback()
            raise e

    async def delete_tenant(self, tenant_id: UUID, current_user: Any) -> None:
        # Verify access
        await self.get_tenant(tenant_id, current_user)

        try:
            # Delete tenant
            await TenantRepository.delete(self.db, tenant_id)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise e
