"""ORM 模型集中注册：保证 Base.metadata 在 create_all 前包含所有表。"""
from app.features.items.models import Item
from app.features.users.models import User

__all__ = ["Item", "User"]