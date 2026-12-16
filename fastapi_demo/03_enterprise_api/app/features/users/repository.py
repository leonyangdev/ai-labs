"""users 领域的数据访问层。

这里同时定义了两样东西：
  1. UserRepository（Protocol）：service 依赖的"接口"，只描述能力，不含实现
  2. SqlUserRepository：基于 SQLAlchemy 的实现

好处：
  - service 不依赖具体实现，测试时换成内存假实现即可，不需要数据库
  - 换 ORM / 换读写分离，只改这一层
"""
from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.users.constants import UserRole
from app.features.users.exceptions import EmailAlreadyExistsError
from app.features.users.models import User


class UserRepository(Protocol):
    """数据访问接口：只有增删查，不包含任何业务判断"""

    async def get(self, user_id: int) -> User | None: ...

    async def get_by_email(self, email: str) -> User | None: ...

    async def list(self, offset: int, limit: int) -> list[User]: ...

    async def count(self) -> int: ...

    async def create(self, name: str, email: str, role: UserRole) -> User: ...

    async def delete(self, user: User) -> None: ...

    async def exists(self, user_id: int) -> bool: ...


class SqlUserRepository:
    """SQLAlchemy 实现。注意：业务异常在这里转译，调用方不需要认识 IntegrityError"""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, user_id: int) -> User | None:
        return await self._session.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        result = await self._session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def list(self, offset: int, limit: int) -> list[User]:
        result = await self._session.execute(
            select(User).order_by(User.id).offset(offset).limit(limit)
        )
        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self._session.execute(select(func.count()).select_from(User))
        return int(result.scalar_one())

    async def create(self, name: str, email: str, role: UserRole) -> User:
        user = User(name=name, email=email, role=role.value)
        self._session.add(user)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            # 数据库约束兜底：即使 service 漏判，这里也能把底层异常翻译成领域异常
            await self._session.rollback()
            raise EmailAlreadyExistsError(email) from exc
        await self._session.refresh(user)
        return user

    async def delete(self, user: User) -> None:
        await self._session.delete(user)
        await self._session.commit()

    async def exists(self, user_id: int) -> bool:
        return await self._session.get(User, user_id) is not None