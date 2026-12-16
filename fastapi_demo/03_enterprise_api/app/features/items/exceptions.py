"""items 领域专属异常。"""
from app.core.exceptions import NotFoundError


class ItemNotFoundError(NotFoundError):
    code = "item_not_found"

    def __init__(self, item_id: int) -> None:
        super().__init__(f"商品 {item_id} 不存在")


class OwnerNotFoundError(NotFoundError):
    code = "owner_not_found"

    def __init__(self, user_id: int) -> None:
        super().__init__(f"所属用户 {user_id} 不存在")