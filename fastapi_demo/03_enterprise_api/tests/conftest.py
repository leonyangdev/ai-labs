"""测试专用的假实现 + 共享 fixture。

核心思想：service 只依赖 Protocol，所以测试可以塞一个纯内存实现进去，
完全不需要 MySQL、不需要建表、不需要事务回滚。
这正是分层带来的最大收益之一。
"""
from collections.abc import Iterator
from datetime import datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.features.items.models import Item
from app.features.items.repository import ItemRepository
from app.features.items.service import ItemService
from app.features.users.constants import UserRole
from app.features.users.models import User
from app.features.users.repository import UserRepository
from app.features.users.service import UserService


class InMemoryUserRepository:
    """满足 UserRepository 协议的内存实现（结构化类型，无需显式继承）"""

    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._next_id = 1

    async def get(self, user_id: int) -> User | None:
        return self._users.get(user_id)

    async def get_by_email(self, email: str) -> User | None:
        return next((u for u in self._users.values() if u.email == email), None)

    async def list(self, offset: int, limit: int) -> list[User]:
        return list(self._users.values())[offset : offset + limit]

    async def count(self) -> int:
        return len(self._users)

    async def create(self, name: str, email: str, role: UserRole) -> User:
        user = User(
            id=self._next_id,
            name=name,
            email=email,
            role=role.value,
            is_active=True,
            created_at=datetime.now(),
        )
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    async def delete(self, user: User) -> None:
        self._users.pop(user.id, None)

    async def exists(self, user_id: int) -> bool:
        return user_id in self._users


class InMemoryItemRepository:
    def __init__(self) -> None:
        self._items: list[Item] = []
        self._next_id = 1

    async def create(self, owner_id: int, title: str, price: Decimal) -> Item:
        item = Item(
            id=self._next_id,
            owner_id=owner_id,
            title=title,
            price=price,
            created_at=datetime.now(),
        )
        self._items.append(item)
        self._next_id += 1
        return item

    async def list_by_owner(self, owner_id: int) -> list[Item]:
        return [i for i in self._items if i.owner_id == owner_id]

    async def get(self, item_id: int) -> Item | None:
        return next((i for i in self._items if i.id == item_id), None)


# ---------------------------------------------------------------- fixtures
@pytest.fixture
def user_repository() -> UserRepository:
    return InMemoryUserRepository()


@pytest.fixture
def user_service(user_repository: UserRepository) -> UserService:
    return UserService(user_repository)


@pytest.fixture
def item_service(user_repository: UserRepository) -> ItemService:
    item_repo: ItemRepository = InMemoryItemRepository()
    # user_repository 同时满足 UserLookup 协议，可直接当跨领域依赖用
    return ItemService(item_repo, user_repository)


@pytest.fixture
def client(user_service: UserService) -> Iterator[TestClient]:
    # 延迟导入，保证依赖覆盖在 app 创建后立刻生效
    from app.features.users.dependencies import get_user_service
    from app.main import create_app

    app = create_app()
    # 关键：把 service 换成基于内存实现的版本
    app.dependency_overrides[get_user_service] = lambda: user_service
    # 不用 with，就不会触发 lifespan → 测试完全不碰 MySQL
    test_client = TestClient(app)
    yield test_client
    test_client.close()