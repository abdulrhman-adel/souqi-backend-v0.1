from pydantic import BaseModel, Field, field_validator
from typing import Dict, List, Optional, Any
from datetime import datetime
from uuid import UUID


class PageBase(BaseModel):
    name: str
    description: Optional[str] = None
    slug: str
    content: Dict[str, Any] = {}
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    is_published: bool = False


class PageCreate(PageBase):
    pass


class PageUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    slug: Optional[str] = None
    content: Optional[Dict[str, Any]] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    is_published: Optional[bool] = None


class Page(PageBase):
    id: UUID
    theme_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ThemeBase(BaseModel):
    name: str
    description: Optional[str] = None
    settings: Dict[str, Any] = {}
    configuration: Dict[str, Any] = {}
    is_active: bool = True


class ThemeCreate(BaseModel):
    name: str
    settings: Dict[str, Any] = {}
    configuration: Dict[str, Any] = {}
    is_active: bool = True


class ThemeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    configuration: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None


class Theme(ThemeBase):
    id: UUID
    tenant_id: UUID
    created_at: datetime
    updated_at: datetime
    # We'll load pages separately to avoid async issues
    pages: List[Page] = []

    model_config = {"from_attributes": True}


class TenantBase(BaseModel):
    name: str
    description: Optional[str] = None
    domain: str
    subdomain: str
    is_active: bool = True


class TenantCreate(TenantBase):
    pass


class TenantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    domain: Optional[str] = None
    subdomain: Optional[str] = None
    is_active: Optional[bool] = None


class Tenant(TenantBase):
    id: UUID
    created_at: datetime
    updated_at: datetime
    theme_ids: List[UUID] = Field(default_factory=list)

    model_config = {"from_attributes": True}

    @field_validator("theme_ids", mode="before")
    def extract_theme_ids(cls, v, info):
        return []  # Safe default for async context