# src/db/ai_readonly.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from src.core.config import settings

_ai_engine = create_async_engine(
    settings.AI_DATABASE_URL,
    pool_pre_ping=True,
    future=True,
)

AIAsyncSessionLocal = async_sessionmaker(
    bind=_ai_engine,
    expire_on_commit=False,
    class_=AsyncSession,
)

async def get_ai_db():
    async with AIAsyncSessionLocal() as session:
        yield session
