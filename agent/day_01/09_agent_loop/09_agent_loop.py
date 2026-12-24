import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from tool_registry import ToolRegistry, Tool
from tools import ListModelsArgs, GetStockArgs, list_models, get_stock

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL")
)

SYSTEM_PROMPT = """
你是一名工业终端智能售前助手。

你的目标是根据用户需求，提供准确的产品信息和选型建议。

规则：
1. 产品功能必须通过产品目录确认。
2. 产品库存必须通过库存工具确认。
3. 禁止编造产品型号、参数及库存。
4. 根据已有工具结果自主决定下一步行动。
5. 多个相互独立的查询可以在同一轮提出。
6. 工具执行失败时，根据错误信息调整行动。
7. 信息不足时主动追问用户。
8. 当任务完成时，直接返回简洁的自然语言答案。
9. 没有满足条件的产品时，明确说明原因。
"""


def call_llm(messages, tools):
    return client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        tools=tools,
        tool_choice="auto",
        extra_body={
            "enable_thinking": False
        }
    )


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


def run_agent_loop(question: str):
    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": question
        }
    ]

    tools = registry.get_schemas()

    max_steps = 8

    for step in range(max_steps):
        print(f"========== Step {step + 1} ==========")

        print(f"第 {step + 1} 轮 llm 前：{json.dumps(messages, ensure_ascii=False, indent=4)}")

        # 1. 调用模型
        response = call_llm(messages, tools)

        # 2. 获取模型生成的 message
        message = response.choices[0].message

        print(f"第 {step + 1} 轮 llm 响应：{response.model_dump_json(indent=4)}")

        # 3. 追加完整 Assistant Message
        messages.append(message.model_dump(exclude_none=True))

        print(f"第 {step + 1} 轮 llm 后：{json.dumps(messages, ensure_ascii=False, indent=4)}")

        # 4. 判断是否正常结束
        finish_reason = response.choices[0].finish_reason
        tool_calls = response.choices[0].message.tool_calls

        if finish_reason == "stop" and not tool_calls:
            return message.content

        if finish_reason != "tool_calls" or not tool_calls:
            return f"模型未正常完成生成，结束原因：{finish_reason}"

        # 5. 遍历所有工具请求
        for (index, call) in enumerate(tool_calls):
            tool_name = call.function.name

            # 6. 通过 registry.execute() 执行工具
            result = registry.execute(
                call.function.name,
                call.function.arguments,
            )
            print(f"{tool_name} 输出: {result}")

            # 7. 追加对应的 Tool Message
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": json.dumps(result, ensure_ascii=False)
            })

            print(f"第 {step + 1} 轮，第 {index + 1} 次 调用工具后：{json.dumps(messages, ensure_ascii=False, indent=4)}")

            # 8. 进入下一轮循环

    print(f"最终 messages：{json.dumps(messages, ensure_ascii=False, indent=4)}")
    return "达到最大执行轮次，任务尚未完成"


if __name__ == "__main__":
    # run_agent_loop("你好，请简单介绍一下你自己。")
    # run_agent_loop("帮我查询P20的库存。")
    answer = run_agent_loop(
        "帮我查询所有支持5G和二维扫码，"
        "并且库存不少于100台的产品。"
    )

    print("最终回答：" + answer)
