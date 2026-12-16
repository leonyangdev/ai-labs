"""统一异常体系 + 全局异常处理器。

设计要点：
  - 业务层只抛 AppError 的子类（如 UserNotFoundError），完全不认识 HTTP
  - 这里统一把异常翻译成 HTTP 状态码和统一响应体
  - 于是"业务规则"和"HTTP 表达"彻底解耦，换框架也不用改业务代码
"""
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    """所有业务异常的基类"""

    status_code: int = 400
    code: str = "app_error"

    def __init__(self, message: str, *, code: str | None = None) -> None:
        self.message = message
        if code is not None:
            self.code = code
        super().__init__(message)


class BadRequestError(AppError):
    status_code = 400
    code = "bad_request"


class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"


def _error_body(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
    """在应用工厂里调用一次，所有路由都不用再写 try/except HTTPException"""

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=_error_body(exc.code, exc.message),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # 把 pydantic 的校验错误也统一成同样的响应结构
        first = exc.errors()[0] if exc.errors() else {}
        location = ".".join(str(p) for p in first.get("loc", []))
        message = f"参数校验失败: {location} {first.get('msg', '')}".strip()
        return JSONResponse(
            status_code=422,
            content=_error_body("validation_error", message),
        )