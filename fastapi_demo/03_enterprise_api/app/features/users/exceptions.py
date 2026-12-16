"""users 领域专属异常：只描述"业务语义"，不含任何 HTTP 信息。

它们的父类都来自 core.exceptions，HTTP 状态码由父类统一决定。
"""
from app.core.exceptions import BadRequestError, ConflictError, NotFoundError


class UserNotFoundError(NotFoundError):
    code = "user_not_found"

    def __init__(self, user_id: int) -> None:
        super().__init__(f"用户 {user_id} 不存在")


class EmailAlreadyExistsError(ConflictError):
    code = "email_already_exists"

    def __init__(self, email: str) -> None:
        super().__init__(f"邮箱 {email} 已被注册")


class ReservedUserNameError(BadRequestError):
    code = "reserved_user_name"

    def __init__(self, name: str) -> None:
        super().__init__(f"{name} 是保留名称，不能使用")