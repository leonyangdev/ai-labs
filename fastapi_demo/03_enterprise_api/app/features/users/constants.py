"""users 领域的常量与枚举：魔法字符串集中在这里，避免散落各处。"""
from enum import StrEnum


class UserRole(StrEnum):
    """用户角色。StrEnum 的好处是它本身就是 str，可直接存库、直接序列化"""

    ADMIN = "admin"
    MEMBER = "member"


# 业务规则用到的保留名，放在常量里便于统一维护和测试引用
RESERVED_USER_NAMES: frozenset[str] = frozenset({"admin", "root", "system"})