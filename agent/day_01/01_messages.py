import json

messages = [
    {
        "role": "system",
        "content": "你是一名专业的工业终端售前工程师。"
    }
]


def add_user_message(content: str):
    messages.append({
        "role": "user",
        "content": content
    })


def add_assistant_message(content: str):
    messages.append({
        "role": "assistant",
        "content": content
    })


def print_messages():
    print(
        json.dumps(
            messages,
            ensure_ascii=False,
            indent=4
        )
    )


def add_tool_call_message(call_id: str, name: str, arguments: dict):
    """添加模型生成的工具调用请求"""
    messages.append({
        "role": "assistant",
        "content": None,
        "tool_calls": [
            {
                "id": call_id,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": json.dumps(arguments, ensure_ascii=False)
                }
            }
        ]
    })


def add_tool_result_message(
        call_id: str,
        result: dict
):
    """添加工具执行结果"""
    messages.append({
        "role": "tool",
        "tool_call_id": call_id,
        "content": json.dumps(result, ensure_ascii=False)
    })


# 第一轮对话
add_user_message("你好，我叫 Leon。")
add_assistant_message("你好，Leon，很高兴为你服务。")

# 第二轮对话
add_user_message("我想了解一下你们的工业手持终端。")
add_assistant_message("请问您的具体使用场景是什么？")

# 第三轮对话
add_user_message("主要用于仓储物流，需要支持5G和二维扫码。")
add_assistant_message("经过筛选，P20 符合你的要求！将调用 get_stock 工具为你查询 P20 的库存。")

print_messages()

# 第四轮对话
add_tool_call_message(
    "call_001",
    "get_stock",
    {"sku": "P20"}
)

add_tool_result_message(
    "call_001",
    {"sku": "P20", "stock": 120}
)

add_assistant_message(
    "P20 目前有120台库存。"
)

print_messages()
