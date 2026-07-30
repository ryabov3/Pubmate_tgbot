from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from config.config import load_config

config = load_config()
db_url = (
    f"mysql+aiomysql://{config.db.db_user}:{config.db.db_password}"
    f"@{config.db.db_host}:{config.db.db_port}/{config.db.db_name}"
)


async_engine = create_async_engine(db_url, pool_pre_ping=True)

async_session_maker = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
