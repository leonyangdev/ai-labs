import json
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)


class GetStockArgs(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid"
    )

    sku: str = Field(
        min_length=1,
        pattern=r"^P[0-9]{2}$",
        description="产品型号，例如P20"
    )


def get_stock(sku: str):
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


tool_registry = {
    "get_stock": get_stock
}

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_stock",
            "description": "查询指定产品型号的实时销售库存",
            "parameters": GetStockArgs.model_json_schema()
        }
    }
]


def call_llm(messages):
    return client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        tools=tools,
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
        "content": "帮我查询P20、P30、P40的库存，并按照库存从高到低排序。"
    }
]

# 第一次调用模型
response = call_llm(messages)

message = response.choices[0].message

print("第一次模型响应")
print(message.model_dump_json(indent=4))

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
        tool_response = tool_registry[tool_name](**tool_args.model_dump())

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
