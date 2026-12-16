"""跨领域协作协议：别的 feature 想看"用户是否存在"，只认这个接口。

这样 items 领域不 import users 领域的 service / repository，
两个方向都不会出现循环依赖，也可以各自独立重构。
"""
from typing import Protocol


class UserLookup(Protocol):
    async def exists(self, user_id: int) -> bool: ...