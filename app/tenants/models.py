import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Table,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.core.db.session import Base

tenant_user = Table(
    "tenant_users",
    Base.metadata,
    Column("tenant_id", UUID(as_uuid=True), ForeignKey("tenants.id"), primary_key=True),
    Column("user_id", UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True),
    Index("ix_tenant_users_tenant_id", "tenant_id"),
    Index("ix_tenant_users_user_id", "user_id"),
)


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    domain = Column(String, unique=True, nullable=True)
    subdomain = Column(String, unique=True, nullable=False)
    settings = Column(JSON, nullable=False, default={})
    is_active = Column(Boolean, default=True, nullable=False)
    active_theme_id = Column(UUID(as_uuid=True), ForeignKey("themes.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    users = relationship("User", secondary=tenant_user, back_populates="tenants")
    themes = relationship(
        "Theme",
        back_populates="tenant",
        cascade="all, delete-orphan",
        foreign_keys="[Theme.tenant_id]",
    )
    active_theme = relationship(
        "Theme", foreign_keys=[active_theme_id], post_update=True, overlaps="themes"
    )


class Theme(Base):
    __tablename__ = "themes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    settings = Column(JSON, nullable=False, default={})
    configuration = Column(JSON, nullable=False, default={})  # Store GrapesJS data
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)

    tenant = relationship("Tenant", back_populates="themes", foreign_keys=[tenant_id])
    pages = relationship("Page", back_populates="theme", cascade="all, delete-orphan")

    __table_args__ = (Index("ix_themes_tenant_id", "tenant_id"),)


class Page(Base):
    __tablename__ = "pages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    slug = Column(String, nullable=False)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    theme_id = Column(UUID(as_uuid=True), ForeignKey("themes.id"), nullable=False)
    content = Column(JSON, nullable=False)
    meta_title = Column(String, nullable=True)
    meta_description = Column(Text, nullable=True)
    meta_keywords = Column(String, nullable=True)
    is_published = Column(Boolean, default=False)
    is_home = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    theme = relationship("Theme", back_populates="pages")
    tenant = relationship("Tenant", backref="pages")

    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uix_page_tenant_slug"),
        Index("ix_pages_slug", "slug"),
        Index("ix_pages_theme_id", "theme_id"),
        Index("ix_pages_tenant_id", "tenant_id"),
    )


class Template(Base):
    __tablename__ = "templates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    type = Column(String, nullable=False)  # "page", "product", "collection", etc.
    thumbnail = Column(String, nullable=True)
    content = Column(JSON, nullable=False)
    is_system = Column(
        Boolean, default=False, nullable=False
    )  # Indicates if this is a system-provided template
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # Templates can be global or tenant-specific
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=True)
    tenant = relationship("Tenant", backref="templates")

    __table_args__ = (
        Index("ix_templates_tenant_id", "tenant_id"),
        Index("ix_templates_type", "type"),
    )
