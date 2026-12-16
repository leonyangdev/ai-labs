"""users 领域的业务逻辑层。

职责边界：
  - 只写"业务规则"（保留名、重复邮箱、不存在即报错）
  - 只依赖 UserRepository 这个接口，不碰 session、不碰 HTTP
  - 抛出的都是领域异常，由 core 的全局处理器翻译成状态码
"""
from app.core.pagination import PageParams
from app.features.users.constants import RESERVED_USER_NAMES
from app.features.users.exceptions import (
    EmailAlreadyExistsError,
    ReservedUserNameError,
    UserNotFoundError,
)
from app.features.users.models import User
from app.features.users.repository import UserRepository
from app.features.users.schemas import UserCreate


class UserService:
    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def create_user(self, payload: UserCreate) -> User:
        name = payload.name.strip()
        email = payload.email.strip().lower()

        # 业务规则 1：保留名不允许注册
        if name.lower() in RESERVED_USER_NAMES:
            raise ReservedUserNameError(name)

        # 业务规则 2：邮箱不能重复（应用层判断，数据库唯一约束再兜一层）
        if await self._repository.get_by_email(email) is not None:
            raise EmailAlreadyExistsError(email)

        return await self._repository.create(name, email, payload.role)

    async def get_user(self, user_id: int) -> User:
        user = await self._repository.get(user_id)
        if user is None:
            raise UserNotFoundError(user_id)
        return user

    async def list_users(self, page: PageParams) -> tuple[list[User], int]:
        users = await self._repository.list(page.offset, page.limit)
        total = await self._repository.count()
        return users, total

    async def delete_user(self, user_id: int) -> None:
        # 直接复用 get_user，保证"不存在就报错"的规则只有一处
        user = await self.get_user(user_id)
        await self._repository.delete(user)