import ssl
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession, async_sessionmaker,create_async_engine
)
from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_pre_ping=True,
    connect_args=(
        {"ssl": ssl.create_default_context()}
        if settings.ENVIRONMENT == "production"
        else {}
    )
)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False
)
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception :
           await session.rollback()
           raise 
        