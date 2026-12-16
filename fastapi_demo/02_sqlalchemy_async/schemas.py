"""Pydantic 模型：负责请求体校验与响应序列化，和 ORM 模型分开。"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


# ---------------- Item ----------------
class ItemCreate(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    price: Decimal = Field(default=Decimal("0.00"), ge=0)


class ItemRead(BaseModel):
    # from_attributes=True 允许直接从 ORM 对象读取属性
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    price: Decimal
    owner_id: int


# ---------------- User ----------------
class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    email: str = Field(min_length=3, max_length=120)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    created_at: datetime
    items: list[ItemRead] = []   # 嵌套返回该用户的 item