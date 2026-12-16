"""users 领域的依赖装配：把 session → repository → service 串起来。

这是唯一知道"用哪个实现"的地方，所以测试里只要 override 这里，就能整体替换。
"""
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.features.users.repository import SqlUserRepository, UserRepository
from app.features.users.service import UserService


async def get_user_repository(
    session: Annotated[AsyncSession, Depends(get_session)],
) -> UserRepository:
    return SqlUserRepository(session)


def get_user_service(
    repository: Annotated[UserRepository, Depends(get_user_repository)],
) -> UserService:
    return UserService(repository)


UserServiceDep = Annotated[UserService, Depends(get_user_service)]