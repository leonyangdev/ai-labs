"""安全相关：这里只做一个极简的 API Key 校验，用来演示"横切依赖"怎么注入。

真实项目这里会是 OAuth2 + JWT + 密码哈希（passlib/bcrypt），
但对分层结构而言完全等价：路由层挂 Depends，业务层不关心认证细节。
"""
from typing import Annotated

from fastapi import Depends, Header

from app.core.config import Settings, get_settings
from app.core.exceptions import UnauthorizedError


async def require_api_key(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    settings: Settings = Depends(get_settings),
) -> None:
    """校验请求头里的 API Key，不匹配直接抛 401"""
    if x_api_key != settings.api_key:
        raise UnauthorizedError("无效的 API Key")


ApiKeyDep = Annotated[None, Depends(require_api_key)]