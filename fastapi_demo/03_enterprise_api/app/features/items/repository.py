"""items 领域的数据访问层。"""
from decimal import Decimal
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.items.models import Item


class ItemRepository(Protocol):
    async def create(self, owner_id: int, title: str, price: Decimal) -> Item: ...

    async def list_by_owner(self, owner_id: int) -> list[Item]: ...

    async def get(self, item_id: int) -> Item | None: ...


class SqlItemRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, owner_id: int, title: str, price: Decimal) -> Item:
        item = Item(owner_id=owner_id, title=title, price=price)
        self._session.add(item)
        await self._session.commit()
        await self._session.refresh(item)
        return item

    async def list_by_owner(self, owner_id: int) -> list[Item]:
        result = await self._session.execute(
            select(Item).where(Item.owner_id == owner_id).order_by(Item.id)
        )
        return list(result.scalars().all())

    async def get(self, item_id: int) -> Item | None:
        return await self._session.get(Item, item_id)