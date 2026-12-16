"""items 领域的 HTTP 层。

路由前缀直接挂在 /users/{user_id}/items 上，和 users 路由共存而不冲突。
"""
from fastapi import APIRouter, status

from app.features.items.dependencies import ItemServiceDep
from app.features.items.models import Item
from app.features.items.schemas import ItemCreate, ItemRead

router = APIRouter(tags=["items"])


@router.post(
    "/users/{user_id}/items",
    response_model=ItemRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_item(
    user_id: int,
    payload: ItemCreate,
    service: ItemServiceDep,
) -> Item:
    return await service.create_item(user_id, payload)


@router.get("/users/{user_id}/items", response_model=list[ItemRead])
async def list_user_items(user_id: int, service: ItemServiceDep) -> list[Item]:
    return await service.list_items(user_id)