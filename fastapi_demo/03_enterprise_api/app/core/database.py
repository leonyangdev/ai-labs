"""数据库基础设施：只提供 engine / 会话 / Base，不包含任何业务查询。"""
from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings

_settings = get_settings()

engine = create_async_engine(
    _settings.database_url,
    echo=False,           # 需要看 SQL 时把这里改成 True
    pool_pre_ping=True,
    pool_recycle=3600,
)

SessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类"""


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """每个请求一个会话；路由层不直接用，只有 repository 依赖它"""
    async with SessionFactory() as session:
        yield session