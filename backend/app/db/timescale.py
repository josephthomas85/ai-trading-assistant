from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

settings = get_settings()

timescale_engine = create_async_engine(settings.timescale_dsn, pool_pre_ping=True)
TimescaleSessionLocal = async_sessionmaker(timescale_engine, expire_on_commit=False)


async def get_timescale_session() -> AsyncGenerator[AsyncSession, None]:
    async with TimescaleSessionLocal() as session:
        yield session
