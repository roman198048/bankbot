"""Базовая конфигурация БД."""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

from app.config import settings

# Создаем движок для асинхронной работы с PostgreSQL
if settings.database_url:
    db_url = settings.database_url
    engine = create_async_engine(
        db_url,
        echo=False,
        future=True
    )
    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False
    )
else:
    engine = None
    AsyncSessionLocal = None


async def get_db() -> AsyncSession:
    """Получить сессию БД."""
    if not AsyncSessionLocal:
        raise RuntimeError("Database not configured")
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Инициализация БД (создание таблиц)."""
    from db.models import Base
    if engine:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

