"""users 领域的接口契约：请求体和响应体，不依赖项目内任何其他模块。"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.features.users.constants import UserRole


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(
        min_length=3,
        max_length=120,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
        description="邮箱格式在入口就拦掉，业务层只处理语义规则",
        examples=["test@qq.com"],
    )
    role: UserRole = UserRole.MEMBER


class UserRead(BaseModel):
    # from_attributes=True：可以直接把 ORM 对象交给它序列化
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: datetime