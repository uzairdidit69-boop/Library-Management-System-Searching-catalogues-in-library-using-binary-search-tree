from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from backend.app.config import get_settings


class Base(DeclarativeBase):
    pass


def build_engine(url: str, use_ssl: bool = False, is_serverless: bool = True) -> AsyncEngine:
    connect_args: dict = {}
    kwargs: dict = {"echo": False, "future": True}

    if url.startswith("postgresql+asyncpg"):
        # Required for Neon PgBouncer transaction pooling (disables prepared statement cache)
        connect_args["statement_cache_size"] = 0
        connect_args["prepared_statement_cache_size"] = 0
        if use_ssl:
            connect_args["ssl"] = "require"
        if is_serverless:
            kwargs["poolclass"] = NullPool
    elif url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

    return create_async_engine(url, connect_args=connect_args, **kwargs)


_settings = get_settings()
_db_url, _use_ssl = _settings.async_database_url
engine = build_engine(_db_url, use_ssl=_use_ssl)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session
