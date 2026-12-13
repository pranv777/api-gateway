import ssl
from collections.abc import AsyncIterator

from fastapi import Request
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)


def create_engine(database_url: str) -> AsyncEngine:
    url = make_url(database_url)
    if url.drivername not in ("postgres", "postgresql", "postgresql+asyncpg"):
        raise ValueError("DATABASE_URL must be a PostgreSQL connection URL")
    query = dict(url.query)
    # Neon gives libpq-style URLs; SQLAlchemy passes query fields as asyncpg keyword arguments.
    # asyncpg uses an SSLContext instead of libpq's sslmode/channel_binding options.
    mode = query.pop("sslmode", query.pop("ssl", None))
    binding = query.pop("channel_binding", None)
    connect_args: dict = {}
    neon = (url.host or "").endswith(".neon.tech")
    if neon or mode in ("require", "verify-ca", "verify-full") or binding == "require":
        connect_args["ssl"] = ssl.create_default_context()
    elif mode in ("disable", "false"):
        connect_args["ssl"] = False
    elif mode is not None:
        connect_args["ssl"] = mode
    url = url.set(drivername="postgresql+asyncpg", query=query)
    return create_async_engine(url, connect_args=connect_args, pool_pre_ping=True, max_overflow=0)


def create_sessionmaker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def get_session(request: Request) -> AsyncIterator[AsyncSession]:
    """Request-scoped session for management endpoints (not used on the proxy path)."""
    async with request.app.state.sessionmaker() as session:
        yield session
