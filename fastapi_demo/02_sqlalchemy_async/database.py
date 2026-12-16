"""异步数据库配置：create_async_engine + 会话工厂 + ORM 基类。

驱动使用 aiomysql，SQLAlchemy 2.0 的异步 API 需要 URL 写成 mysql+aiomysql://
"""
import os
from collections.abc import AsyncGenerator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

# 自动读取项目根目录的 .env（存在才会加载，已存在的环境变量优先级更高）
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

# ---------------- 连接参数（可用环境变量或 .env 覆盖）----------------
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "fastapi_demo")

DATABASE_URL = (
    f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    "?charset=utf8mb4"
)

# echo=True 会把每条 SQL 打到控制台，学习阶段很方便，生产环境建议关掉
engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,   # 取连接前先 ping，避免 MySQL 主动断开导致的 "server has gone away"
    pool_recycle=3600,    # 连接最长复用 1 小时
)

# expire_on_commit=False：commit 之后对象仍可读，避免返回响应时触发额外查询
SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """所有 ORM 模型的基类（SQLAlchemy 2.0 写法）"""


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI 依赖注入：每个请求一个独立会话，请求结束自动关闭"""
    async with SessionLocal() as session:
        yield session