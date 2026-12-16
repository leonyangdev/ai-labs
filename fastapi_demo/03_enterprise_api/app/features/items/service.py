"""items 领域业务逻辑。

注意第二个参数的类型是 shared.UserLookup，而不是 users 的 service/repository。
"""
from app.features.items.exceptions import OwnerNotFoundError
from app.features.items.models import Item
from app.features.items.repository import ItemRepository
from app.features.items.schemas import ItemCreate
from app.shared.user_lookup import UserLookup


class ItemService:
    def __init__(self, repository: ItemRepository, user_lookup: UserLookup) -> None:
        self._repository = repository
        self._user_lookup = user_lookup

    async def create_item(self, owner_id: int, payload: ItemCreate) -> Item:
        # 跨领域校验：只通过 UserLookup 协议问"这个人存在吗"
        if not await self._user_lookup.exists(owner_id):
            raise OwnerNotFoundError(owner_id)
        return await self._repository.create(owner_id, payload.title, payload.price)

    async def list_items(self, owner_id: int) -> list[Item]:
        if not await self._user_lookup.exists(owner_id):
            raise OwnerNotFoundError(owner_id)
        return await self._repository.list_by_owner(owner_id)