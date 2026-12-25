import json
import time
from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ValidationError


@dataclass
class Tool:
    name: str
    description: str
    function: Callable
    args_schema: type[BaseModel]

    # 默认不自动重试
    max_retries: int = 0


class ToolRegistry:

    def __init__(self):
        self.tools: dict[str, Tool] = {}

    def register(self, tool: Tool):
        """注册工具"""

        if tool.name in self.tools:
            raise ValueError(f"工具已存在：{tool.name}")

        self.tools[tool.name] = tool

    def get_tool(self, name: str) -> Tool:
        """获取工具"""

        if name not in self.tools:
            raise ValueError(f"工具不存在：{name}")

        return self.tools[name]

    def get_schemas(self) -> list[dict]:
        """生成模型需要的工具描述"""

        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": (
                        tool.args_schema.model_json_schema()
                    )
                }
            }
            for tool in self.tools.values()
        ]

    # 这里的 * 表示后面的 cache 必须使用关键字参数传递
    def execute(
            self,
            name: str,
            arguments: str,
            *,
            cache: dict | None = None
    ):

        # 1. 工具名称校验
        if name not in self.tools:
            return {
                "success": False,
                "error": "UNKNOWN_TOOL",
                "available_tools": list(self.tools)
            }

        tool = self.tools[name]

        # 2. 参数校验
        try:
            args = tool.args_schema.model_validate_json(
                arguments
            )

        except ValidationError as e:
            return {
                "success": False,
                "error": "INVALID_ARGUMENTS",
                "details": e.errors(
                    include_input=False,
                    include_url=False,
                    include_context=False
                )
            }

        # 构建缓存 Key, 元组
        call_key = (
            name,
            json.dumps(
                args.model_dump(),
                sort_keys=True,
            )
        )

        if cache is not None and call_key in cache:
            print(f"命中工具缓存：{call_key}")

            return cache[call_key]

        # 3. 执行工具
        try:
            result = self.execute_with_retry(
                func=tool.function,
                kwargs=args.model_dump(),
                max_retries=tool.max_retries
            )

            # 4. 判断业务异常
            if isinstance(result, dict) and "error" in result:
                return {
                    "success": False,
                    "error": "BUSINESS_ERROR",
                    "message": result["error"]
                }

            output = {
                "success": True,
                "data": result
            }

            if cache is not None:
                cache[call_key] = output

            return output

        except (TimeoutError, ConnectionError):
            return {
                "success": False,
                "error": "SERVICE_UNAVAILABLE",
                "message": "工具服务暂时不可用，重试已耗尽"
            }

        except Exception:
            return {
                "success": False,
                "error": "TOOL_EXECUTION_ERROR",
                "message": "工具执行异常"
            }

    def execute_with_retry(self, func, kwargs, max_retries=3):

        for attempt in range(max_retries + 1):

            try:
                return func(**kwargs)

            except (TimeoutError, ConnectionError):

                if attempt == max_retries:
                    raise

                delay = 2 ** attempt

                print(f"执行失败，等待 {delay} 秒后重试")

                time.sleep(delay)
