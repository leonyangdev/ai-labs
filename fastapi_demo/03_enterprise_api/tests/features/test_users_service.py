"""service 层单元测试：不需要数据库、不需要 HTTP。

如果 service 里混进了 session 或 HTTPException，这些测试根本写不出来，
所以它们同时也是"分层是否干净"的检验器。
"""
import pytest

from app.core.pagination import PageParams
from app.features.users.exceptions import (
    EmailAlreadyExistsError,
    ReservedUserNameError,
    UserNotFoundError,
)
from app.features.users.schemas import UserCreate
from app.features.users.service import UserService


async def test_create_user_success(user_service: UserService) -> None:
    user = await user_service.create_user(
        UserCreate(name="小明", email="Ming@Example.com")
    )

    assert user.id == 1
    # 邮箱在 service 里被规整为小写
    assert user.email == "ming@example.com"
    assert user.role == "member"


async def test_create_user_duplicate_email(user_service: UserService) -> None:
    await user_service.create_user(UserCreate(name="小明", email="a@b.com"))

    with pytest.raises(EmailAlreadyExistsError):
        await user_service.create_user(UserCreate(name="小红", email="a@b.com"))


async def test_create_user_reserved_name(user_service: UserService) -> None:
    with pytest.raises(ReservedUserNameError):
        await user_service.create_user(UserCreate(name="ADMIN", email="admin@b.com"))


async def test_get_missing_user(user_service: UserService) -> None:
    with pytest.raises(UserNotFoundError):
        await user_service.get_user(999)


async def test_list_users_pagination(user_service: UserService) -> None:
    for i in range(5):
        await user_service.create_user(
            UserCreate(name=f"用户{i}", email=f"u{i}@b.com")
        )

    users, total = await user_service.list_users(PageParams(offset=1, limit=2))

    assert total == 5
    assert [u.name for u in users] == ["用户1", "用户2"]


async def test_delete_missing_user(user_service: UserService) -> None:
    with pytest.raises(UserNotFoundError):
        await user_service.delete_user(123)