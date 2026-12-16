"""FastAPI + SQLAlchemy 2.0（异步）+ aiomysql 的最小 CRUD 示例。

启动前准备：
  1. 有一个可用的 MySQL（本项目用 Docker 起了一个，见下方命令），并确保库已创建：
       docker run -d --name ai-labs-mysql \\
         -e MYSQL_ROOT_PASSWORD=demo123456 -e MYSQL_DATABASE=fastapi_demo \\
         -p 3306:3306 mysql:latest
       uv run python -m fastapi_demo.02_sqlalchemy_async.create_db

  2. 启动服务（连接信息用环境变量覆盖，默认 root/空密码/fastapi_demo）：
       DB_PASSWORD=demo123456 uv run uvicorn fastapi_demo.02_sqlalchemy_async.main:app --reload

  3. 打开 http://127.0.0.1:8000/docs 直接试接口
"""
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from .database import Base, engine, get_session
from .models import Item, User
from .schemas import ItemCreate, ItemRead, UserCreate, UserRead


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 应用启动时：把 ORM 模型同步成真实表（教学项目够用，生产请用 Alembic 迁移）
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # 应用关闭时：释放连接池
    await engine.dispose()


app = FastAPI(title="FastAPI + SQLAlchemy Async Demo", lifespan=lifespan)


# ---------------------------------------------------------------- 基础健康检查
@app.get("/health", tags=["health"])
async def health(session: AsyncSession = Depends(get_session)):
    """确认服务与数据库都正常：执行 SELECT 1"""
    result = await session.execute(text("SELECT 1"))
    return {"status": "ok", "db": result.scalar()}


# ---------------------------------------------------------------------- 用户
@app.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    tags=["users"],
)
async def create_user(
    payload: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    """新增用户。name / email 唯一，重复则返回 409"""
    user = User(name=payload.name, email=payload.email)
    session.add(user)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="name 或 email 已存在",
        )
    await session.refresh(user)  # 取回数据库生成的 id、created_at
    return user


@app.get("/users", response_model=list[UserRead], tags=["users"])
async def list_users(session: AsyncSession = Depends(get_session)):
    """查询全部用户，items 因为 lazy="selectin" 会被一并加载（不会触发懒加载报错）"""
    result = await session.execute(select(User).order_by(User.id))
    return result.scalars().all()


@app.get("/users/{user_id}", response_model=UserRead, tags=["users"])
async def get_user(user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@app.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["users"])
async def delete_user(user_id: int, session: AsyncSession = Depends(get_session)):
    """删除用户；因为 cascade="all, delete-orphan"，它的 items 会一起被删除"""
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")
    await session.delete(user)
    await session.commit()


# ---------------------------------------------------------------------- 商品
@app.post(
    "/users/{user_id}/items",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
    tags=["items"],
)
async def add_item(
    user_id: int,
    payload: ItemCreate,
    session: AsyncSession = Depends(get_session),
):
    """给指定用户新增一条 item，顺带演示外键校验"""
    user = await session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="用户不存在")

    item = Item(title=payload.title, price=payload.price, owner_id=user_id)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item


@app.get("/items", response_model=list[ItemRead], tags=["items"])
async def list_items(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(Item).order_by(Item.id))
    return result.scalars().all()