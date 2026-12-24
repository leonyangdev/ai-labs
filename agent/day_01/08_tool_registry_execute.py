import json
import os
import time

from dataclasses import dataclass
from typing import Callable

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError

load_dotenv(override=True)


class ToolArgs(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )


class ListModelsArgs(ToolArgs):
    pass


class GetStockArgs(ToolArgs):
    sku: str = Field(
        min_length=1,
        description="产品型号"
    )


def list_models():
    """查询所有产品型号及参数"""

    return [
        {"sku": "P10", "5g": False, "scanner": True},
        {"sku": "P20", "5g": True, "scanner": True},
        {"sku": "P30", "5g": True, "scanner": True},
        {"sku": "P40", "5g": True, "scanner": False}
    ]

count = 0

def get_stock(sku: str):
    global count

    count += 1

    print(f"第 {count} 次调用库存服务")

    if count <= 2:
        raise TimeoutError("库存服务超时")

    stocks = {
        "P10": 200,
        "P20": 120,
        "P30": 40,
        "P40": 180
    }

    if sku not in stocks:
        return {
            "error": "产品不存在"
        }

    return {
        "sku": sku,
        "stock": stocks[sku]
    }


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

    def execute(self, name: str, arguments: str):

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

            return {
                "success": True,
                "data": result
            }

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

    def execute_with_retry(func, kwargs, max_retries=3):

        for attempt in range(max_retries + 1):

            try:
                return func(**kwargs)

            except (TimeoutError, ConnectionError):

                if attempt == max_retries:
                    raise

                delay = 2 ** attempt

                print(f"执行失败，等待 {delay} 秒后重试")

                time.sleep(delay)


registry = ToolRegistry()

registry.register(
    Tool(
        name="list_models",
        description="查询所有产品型号及功能参数",
        function=list_models,
        args_schema=ListModelsArgs
    )
)

registry.register(
    Tool(
        name="get_stock",
        description="查询指定产品型号的库存",
        function=get_stock,
        args_schema=GetStockArgs,
        max_retries=3
    )
)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)


def call_llm(messages):
    return client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        tools=registry.get_schemas(),
        tool_choice="auto",
        extra_body={
            "enable_thinking": False
        }
    )


messages = [
    {
        "role": "system",
        "content": "你是一名工业终端售前助手，库存必须通过工具查询。"
    },
    {
        "role": "user",
        "content": "帮我查询 P20、P30、P40 的库存，并按照库存从高到低排序。"
    }
]

# # 测试1：正常调用
# print(
#     registry.execute(
#         "get_stock",
#         '{"sku":"P20"}'
#     )
# )
#
# # 测试2：无参数工具
# print(
#     registry.execute(
#         "list_models",
#         '{}'
#     )
# )
#
# # 测试3：自动生成 Schema
# print(
#     json.dumps(
#         registry.get_schemas(),
#         ensure_ascii=False,
#         indent=4
#     )
# )

# 未知工具
# registry.execute("unknown_tool", "{}")

# 缺少参数
# registry.execute("get_stock", "{}")

# 多余参数
# registry.execute(
#     "get_stock",
#     '{"sku":"P20","count":100}'
# )

# 第一次调用模型
response = call_llm(messages)

message = response.choices[0].message

print("第一次模型响应")
print(response.model_dump_json(indent=4))

if message.tool_calls:

    # TODO 1：追加完整的 Assistant Message
    messages.append(message.model_dump(exclude_none=True))

    for call in message.tool_calls:
        # TODO 2：获取工具调用 ID
        id = call.id

        # TODO 3：获取工具名称
        tool_name = call.function.name

        # TODO 4：解析工具参数
        # tool_args = json.loads(call.function.arguments)
        tool_args = GetStockArgs.model_validate_json(
            call.function.arguments
        )

        # TODO 5：通过工具注册表动态执行函数
        tool_response = registry.execute(
            name=call.function.name,
            arguments=tool_args.model_dump(),
        )

        # TODO 6：构建 Tool Message
        tool_message = {
            "role": "tool",
            "tool_call_id": id,
            "content": json.dumps(tool_response, ensure_ascii=False, indent=4),
        }

        # TODO 7：将 Tool Message 追加到 messages
        messages.append(tool_message)

        pass

    # 打印完整的上下文
    print("第二次调用前的完整 Messages")

    print(
        json.dumps(
            messages,
            ensure_ascii=False,
            indent=4
        )
    )

    # TODO 8：第二次调用模型
    response = call_llm(messages)

    # TODO 9：打印完整响应及最终回答
    print("第二次模型响应")
    print(response.model_dump_json(indent=4))
else:

    print(message.content)
