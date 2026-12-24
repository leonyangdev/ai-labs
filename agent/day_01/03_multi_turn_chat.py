import os

from anyio.lowlevel import current_token
from dotenv import load_dotenv
from ir_datasets.lazy_libs import json
from openai import OpenAI, base_url, api_key

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

messages = [
    {
        "role": "system",
        "content": "你是一名专业的工业终端售前工程师，请简洁回答。"
    }
]

total_tokens = 0


def call_llm(messages):
    """调用大模型"""

    # TODO 1：调用大模型并返回完整响应
    pass


def chat():
    """实现连续多轮对话"""

    global total_tokens

    while True:

        question = input("User: ")

        if question in ["exit", "quit"]:
            break

        # TODO 2：追加用户消息
        messages.append({
            "role": "user",
            "content": question
        })

        # TODO 3：调用大模型
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=messages
        )

        # TODO 4：获取并打印模型回答
        assistant_message = response.choices[0].message.content
        print(f"Assistant: {assistant_message}")

        # TODO 5：追加 Assistant Message
        messages.append({
            "role": "assistant",
            "content": assistant_message
        })

        # TODO 6：打印本次 Token 消耗
        current_input = response.usage.prompt_tokens
        current_output = response.usage.completion_tokens
        current_token_cost = response.usage.total_tokens

        print(f"本轮输入: {current_input}")
        print(f"本轮输出: {current_output}")
        print(f"本轮总计: {current_token_cost} tokens")

        # TODO 7：累计并打印整个会话的 Token 消耗
        total_tokens += current_token_cost
        print(f"累计消耗: {total_tokens} tokens")

        print(f"当前消息数量: {len(messages)} messages")


"""
验证 Assistant Message 的作用
保留所有 User Message，但是注释掉追加 Assistant Message 的代码。

然后依次询问：

User: 请你随机生成一个8位数字的编号。
User: 你刚才生成的编号是多少？

观察结果。
"""
def chat2():
    """实现连续多轮对话"""

    global total_tokens

    while True:

        question = input("User: ")

        if question in ["exit", "quit"]:
            break

        # TODO 2：追加用户消息
        messages.append({
            "role": "user",
            "content": question
        })

        last_message = messages[-1]

        # TODO 3：调用大模型
        response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=messages
        )

        # TODO 4：获取并打印模型回答
        assistant_message = response.choices[0].message.content
        print(f"Assistant: {assistant_message}")

        # TODO 5：追加 Assistant Message
        # messages.append({
        #     "role": "assistant",
        #     "content": assistant_message
        # })

        # TODO 6：打印本次 Token 消耗
        current_input = response.usage.prompt_tokens
        current_output = response.usage.completion_tokens
        current_token_cost = response.usage.total_tokens

        print(f"本轮输入: {current_input}")
        print(f"本轮输出: {current_output}")
        print(f"本轮总计: {current_token_cost} tokens")

        # TODO 7：累计并打印整个会话的 Token 消耗
        total_tokens += current_token_cost
        print(f"累计消耗: {total_tokens} tokens")

        print(f"当前消息数量: {len(messages)} messages")

        print(json().dumps(messages, ensure_ascii=False))
if __name__ == "__main__":
    # chat()
    chat2()