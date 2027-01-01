from collections.abc import AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


class Base(DeclarativeBase):
    pass


engine_kwargs: dict = {"echo": settings.DEBUG, "future": True}
if not settings.DATABASE_URL.startswith("sqlite"):
    engine_kwargs.update({"pool_pre_ping": True, "pool_size": 10, "max_overflow": 20})

engine = create_async_engine(settings.DATABASE_URL, **engine_kwargs)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def set_rls_context(session: AsyncSession, merchant_id: str, outlet_id: str | None = None) -> None:
    """Apply PostgreSQL session variables for Row-Level Security (SEC-01/SEC-02)."""
    if settings.DATABASE_URL.startswith("sqlite"):
        return
    try:
        await session.execute(
            text("SELECT set_config('app.current_merchant_id', :mid, true)"),
            {"mid": merchant_id},
        )
        if outlet_id:
            await session.execute(
                text("SELECT set_config('app.current_outlet_id', :oid, true)"),
                {"oid": outlet_id},
            )
    except Exception:
        pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
