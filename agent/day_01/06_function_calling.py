import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_stock",
            "description": "查询指定产品型号的实时销售库存",
            "parameters": {
                "type": "object",
                "properties": {
                    "sku": {
                        "type": "string",
                        "description": "产品型号，例如 P20、P30"
                    }
                },
                "required": ["sku"],
                "additionalProperties": False
            }
        }
    }
]

messages = [
    {
        "role": "system",
        "content": "你是一名工业终端售前助手，库存信息必须通过工具查询。"
    },
    {
        "role": "user",
        "content": "帮我查询P20、P30和P40的库存。"
    }
]

response = client.chat.completions.create(
    model=os.getenv("MODEL_NAME"),
    messages=messages,
    tools=tools,
    tool_choice="auto",
    extra_body={
        "enable_thinking": False
    }
)

print(response.model_dump_json(indent=4))

message = response.choices[0].message


for call in message.tool_calls or []:

    print("调用ID", call.id)
    print("工具类型", call.type)
    print("工具名称", call.function.name)
    print("工具参数", call.function.arguments)
    print("参数类型", type(call.function.arguments))

print("模型回答", message.content)

print("工具请求", message.tool_calls)

print("结束原因", response.choices[0].finish_reason)
