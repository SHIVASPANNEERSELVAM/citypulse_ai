import ssl
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


def _prepare_database_config(raw_url: str) -> tuple[str, dict, dict]:
    """Normalize DATABASE_URL for async SQLAlchemy and configure driver connect_args."""
    cleaned_url = raw_url.strip().strip('"').strip("'")
    if cleaned_url.startswith("sqlite"):
        return cleaned_url, {"check_same_thread": False}, {}

    # Normalize postgres:// or postgresql:// to postgresql+asyncpg://
    if cleaned_url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + cleaned_url[len("postgres://"):]
    elif cleaned_url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + cleaned_url[len("postgresql://"):]
    else:
        url = cleaned_url

    connect_args: dict = {}
    if url.startswith("postgresql+asyncpg://"):
        parsed = urlparse(url)
        query_params = dict(parse_qsl(parsed.query, keep_blank_values=True))
        sslmode = query_params.pop("sslmode", None)
        # asyncpg rejects libpq-specific query params like sslmode and channel_binding
        query_params.pop("channel_binding", None)

        needs_ssl = (
            sslmode in {"require", "verify-ca", "verify-full"}
            or (sslmode != "disable" and parsed.hostname and "neon.tech" in parsed.hostname)
        )
        if needs_ssl:
            connect_args["ssl"] = ssl.create_default_context()

        clean_query = urlencode(query_params)
        url = urlunparse(parsed._replace(query=clean_query))

    engine_kwargs = {"pool_pre_ping": True}
    return url, connect_args, engine_kwargs


_db_url, _connect_args, _engine_kwargs = _prepare_database_config(settings.DATABASE_URL)

engine = create_async_engine(
    _db_url,
    echo=settings.DEBUG,
    connect_args=_connect_args,
    **_engine_kwargs,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def init_db():
    """Create all tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def check_database_connection() -> str:
    """Verify live database connectivity using SELECT 1."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return "connected"
    except Exception:
        return "disconnected"


def get_database_status() -> str:
    """Return a human-readable label for the active SQLAlchemy engine dialect."""
    if engine.dialect.name == "postgresql":
        return "PostgreSQL (asyncpg)"
    if engine.dialect.name == "sqlite":
        return "SQLite (local)"
    return engine.dialect.name


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
