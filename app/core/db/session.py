from contextlib import asynccontextmanager
from contextvars import ContextVar, Token
from enum import Enum
from typing import AsyncGenerator, Optional, Any, Union

from sqlalchemy import ClauseElement, Engine, Connection
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_scoped_session,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, Session
from sqlalchemy.orm._typing import _O
from sqlalchemy.orm.session import _EntityBindKey, _SessionBind
from sqlalchemy.sql.expression import Delete, Insert, Update

from app.core.config import settings

# Context variable for maintaining session scope across async boundaries
session_context_var: ContextVar[str] = ContextVar("session_context_var")

def get_session_context() -> str:
    """Retrieve the current session context identifier."""
    return session_context_var.get()

def set_session_context(value: str) -> Token:
    """Set a new session context identifier and return the context token."""
    return session_context_var.set(value)

def reset_session_context(token: Token) -> None:
    """Reset the session context using the provided token."""
    session_context_var.reset(token)

class EngineTypes(str, Enum):
    """Enum defining the types of database engines for read/write operations."""
    READ = "read"
    WRITE = "write"

# Initialize database engines for read and write operations
# In production, READ could point to a replica while WRITE to the primary DB
engines = {
    EngineTypes.READ: create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG),
    EngineTypes.WRITE: create_async_engine(settings.DATABASE_URL, echo=settings.DEBUG),
}

class RoutingSession(Session):
    """
       Custom SQLAlchemy Session that routes queries to different database engines
       based on the operation type (read vs write).
       """
    def get_bind(self, mapper: Optional[_EntityBindKey[_O]] = None, clause: Optional[ClauseElement] = None, **kw: Any,) -> Union[Engine, Connection]:
        """
            Override SQLAlchemy's get_bind to implement read/write routing.
            Routes to WRITE engine if:
              - Session is flushing
              - Query is an INSERT, UPDATE, or DELETE
            Otherwise routes to READ engine.
            """
        if self._flushing or isinstance(clause, (Insert, Update, Delete)):
            return engines[EngineTypes.WRITE].sync_engine
        else:
            return engines[EngineTypes.READ].sync_engine


# Create an async session factory with our custom routing session
_async_session_factory = async_sessionmaker(
    class_=AsyncSession,
    sync_session_class=RoutingSession,
    expire_on_commit=False
)


# Create a scoped session that maintains session state across async context switches
session = async_scoped_session(
    session_factory=_async_session_factory,
    scopefunc=get_session_context
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""
    pass

@asynccontextmanager
async def session_factory() -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database sessions.
    Provides a convenient way to manage session lifecycle with automatic cleanup.

    Usage:
        async with session_factory() as session:
            result = await session.execute(...)
            await session.commit()
    """
    _session = async_sessionmaker(
        class_=AsyncSession,
        sync_session_class=RoutingSession,
        expire_on_commit=False,
    )()
    try:
        yield _session
    finally:
        await _session.close()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get a database session.
    For use with FastAPI's dependency injection system.
    """
    _session = async_sessionmaker(
        class_=AsyncSession,
        sync_session_class=RoutingSession,
        expire_on_commit=False,
    )()
    try:
        yield _session
    finally:
        await _session.close()
