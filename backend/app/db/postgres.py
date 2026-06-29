from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

settings = get_settings()

postgres_engine = create_async_engine(settings.postgres_dsn, pool_pre_ping=True)
PostgresSessionLocal = async_sessionmaker(postgres_engine, expire_on_commit=False)


async def get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
    async with PostgresSessionLocal() as session:
        yield session
