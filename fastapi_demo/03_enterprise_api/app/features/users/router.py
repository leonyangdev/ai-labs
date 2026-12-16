"""users 领域的 HTTP 层：只做参数接收、调用 service、返回响应。

注意这里出现的关键词：没有 session、没有 select、没有 commit。
路由对"数据怎么存"完全无知，这就是分层带来的隔离。
"""
from fastapi import APIRouter, Depends, Response, status

from app.core.pagination import Page, PageDep
from app.core.security import require_api_key
from app.features.users.dependencies import UserServiceDep
from app.features.users.models import User
from app.features.users.schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, service: UserServiceDep) -> User:
    return await service.create_user(payload)


@router.get("", response_model=Page[UserRead])
async def list_users(page: PageDep, service: UserServiceDep) -> dict[str, object]:
    users, total = await service.list_users(page)
    # 直接返回 dict，由 response_model=Page[UserRead] 负责校验与序列化
    return {"total": total, "items": users}


@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, service: UserServiceDep) -> User:
    return await service.get_user(user_id)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_api_key)],  # 写操作要求 API Key
)
async def delete_user(user_id: int, service: UserServiceDep) -> Response:
    await service.delete_user(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)