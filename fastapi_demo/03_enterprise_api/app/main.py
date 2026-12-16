"""应用工厂：所有 cross-cutting 能力在这里组装一次。

生产环境用 uvicorn 时的入口：
    cd fastapi_demo/03_enterprise_api
    uv run uvicorn app.main:app --reload
"""
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  导入即注册所有 ORM 表
from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.core.middleware import RequestContextMiddleware
from app.features.items.router import router as items_router
from app.features.users.router import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # 启动：建表（教学项目够用；生产环境应交给 Alembic 迁移）
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # 关闭：释放连接池
    await engine.dispose()


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, lifespan=lifespan)

    # 横切能力统一挂载，业务模块无需感知
    app.add_middleware(RequestContextMiddleware)
    register_exception_handlers(app)

    # 每个 feature 只暴露一个 router，main.py 保持"列表式"的可读性
    app.include_router(users_router, prefix="/api/v1")
    app.include_router(items_router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()