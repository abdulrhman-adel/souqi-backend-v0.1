from pydantic import BaseModel, Field, validator
from typing import Dict, List, Optional, Any, Union
from uuid import UUID
from datetime import datetime

# Tenant schemas
class TenantBase(BaseModel):
    name: str
    description: Optional[str] = None
    domain: Optional[str] = None
    subdomain: str
    settings: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True

class TenantCreate(TenantBase):
    pass

class TenantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    domain: Optional[str] = None
    subdomain: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    active_theme_id: Optional[UUID] = None

class Tenant(TenantBase):
    id: UUID
    active_theme_id: Optional[UUID] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# Theme schemas
class ThemeBase(BaseModel):
    name: str
    description: Optional[str] = None
    settings: Dict[str, Any] = Field(default_factory=dict)
    configuration: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = True
    tenant_id: UUID

class ThemeCreate(ThemeBase):
    pass

class ThemeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None
    configuration: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None

class Theme(ThemeBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True

# Page schemas
class PageBase(BaseModel):
    name: str
    description: Optional[str] = None
    slug: str
    tenant_id: UUID
    theme_id: UUID
    content: Dict[str, Any]
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    is_published: bool = False
    is_home: bool = False

class PageCreate(PageBase):
    pass

class PageUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    slug: Optional[str] = None
    theme_id: Optional[UUID] = None
    content: Optional[Dict[str, Any]] = None
    meta_title: Optional[str] = None
    meta_description: Optional[str] = None
    meta_keywords: Optional[str] = None
    is_published: Optional[bool] = None
    is_home: Optional[bool] = None

class Page(PageBase):
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True