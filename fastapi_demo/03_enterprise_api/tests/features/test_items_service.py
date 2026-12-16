"""items 领域测试：重点验证跨领域协作只通过 UserLookup 协议完成。"""
from decimal import Decimal

import pytest

from app.features.items.exceptions import OwnerNotFoundError
from app.features.items.schemas import ItemCreate
from app.features.items.service import ItemService
from app.features.users.schemas import UserCreate
from app.features.users.service import UserService


async def test_create_item_owner_not_found(item_service: ItemService) -> None:
    with pytest.raises(OwnerNotFoundError):
        await item_service.create_item(999, ItemCreate(title="键盘", price=Decimal("1")))


async def test_create_and_list_items(
    item_service: ItemService, user_service: UserService
) -> None:
    user = await user_service.create_user(UserCreate(name="小明", email="ming@b.com"))

    await item_service.create_item(user.id, ItemCreate(title="键盘", price=Decimal("199.90")))
    await item_service.create_item(user.id, ItemCreate(title="鼠标", price=Decimal("89.00")))

    items = await item_service.list_items(user.id)
    assert [i.title for i in items] == ["键盘", "鼠标"]