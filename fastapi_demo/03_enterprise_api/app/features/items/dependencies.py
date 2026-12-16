"""items 领域的依赖装配（composition root）。

这里是全项目唯一"知道具体实现"的地方：
  - 业务层只认 ItemRepository / UserLookup 两个协议
  - 装配层把 SQL 实现传进去
把实现绑定集中在装配层，正是依赖倒置的落地方式。
"""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.features.items.repository import ItemRepository, SqlItemRepository
from app.features.items.service import ItemService
from app.features.users.repository import SqlUserRepository
from app.shared.user_lookup import UserLookup


async def get_item_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> ItemRepository:
    return SqlItemRepository(session)


async def get_user_lookup(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserLookup:
    # 复用 users 领域的 SQL 实现，但对外只暴露 UserLookup 协议
    return SqlUserRepository(session)


def get_item_service(
    repository: Annotated[ItemRepository, Depends(get_item_repository)],
    user_lookup: Annotated[UserLookup, Depends(get_user_lookup)],
) -> ItemService:
    return ItemService(repository, user_lookup)


ItemServiceDep = Annotated[ItemService, Depends(get_item_service)]