import json
import os
import time
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import OpenAI, APITimeoutError

from tool_registry import ToolRegistry, Tool
from tools import ListModelsArgs, GetStockArgs, list_models, get_stock
from tracer import AgentTracer, Span

load_dotenv(override=True)

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    timeout=30.0,
    max_retries=2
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


@dataclass
class AgentResult:
    status: str

    answer: str

    trace_id: str

    total_tokens: int

    duration_ms: float


def run_agent_loop(question: str):
    tracer = AgentTracer()

    try:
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
        # 单位是 s
        max_duration = 120

        deadline = time.monotonic() + max_duration

        tool_cache = {}

        # 连续无进展检测
        no_progress_steps = 0
        # 最大连续无进展检测轮数
        max_no_progress_steps = 2

        for step in range(max_steps):
            print(f"========== Step {step + 1} ==========")

            # 模型调用前检查
            if time.monotonic() >= deadline:
                return "Agent 任务执行超时"

            print(f"第 {step + 1} 轮 llm 前：{json.dumps(messages, ensure_ascii=False, indent=4)}")

            # 1. 调用模型
            try:
                start = time.perf_counter()
                response = call_llm(messages, tools)
                duration_ms = (
                                      time.perf_counter() - start
                              ) * 1000
            except APITimeoutError as e:
                return f"模型调用超时：{e}"

            # 2. 获取模型生成的 message
            choice = response.choices[0]
            message = choice.message

            print(f"第 {step + 1} 轮 llm 响应：{response.model_dump_json(indent=4)}")

            tracer.add_span(
                Span(
                    step=step + 1,
                    span_type="llm",
                    name=response.model,
                    duration_ms=round(duration_ms, 2),
                    success=choice.finish_reason in (
                        "stop",
                        "tool_calls"
                    ),
                    input_tokens=response.usage.prompt_tokens,
                    output_tokens=response.usage.completion_tokens,
                    input_data={
                        "message_count": len(messages)
                    },
                    output_data={
                        "finish_reason": choice.finish_reason,
                        "tools": [
                            call.function.name
                            for call in message.tool_calls or []
                        ]
                    }
                )
            )

            # 3. 追加完整 Assistant Message
            messages.append(message.model_dump(exclude_none=True))

            print(f"第 {step + 1} 轮 llm 后：{json.dumps(messages, ensure_ascii=False, indent=4)}")

            # 4. 判断是否正常结束
            finish_reason = response.choices[0].finish_reason
            tool_calls = response.choices[0].message.tool_calls

            if finish_reason == "stop" and not tool_calls:
                print(f"最终 messages：{json.dumps(messages, ensure_ascii=False, indent=4)}")

                return message.content

            if finish_reason != "tool_calls" or not tool_calls:
                return f"模型未正常完成生成，结束原因：{finish_reason}"

            cache_size_before = len(tool_cache)

            # 5. 遍历所有工具请求
            for (index, call) in enumerate(tool_calls):

                # 每个工具执行前检查
                if time.monotonic() >= deadline:
                    return "Agent 任务执行超时"

                # for (index, _) in enumerate(range(5)):
                tool_name = call.function.name

                # 6. 通过 registry.execute() 执行工具
                start = time.perf_counter()
                result = registry.execute(
                    call.function.name,
                    call.function.arguments,
                    cache=tool_cache,
                )
                duration_ms = (
                                      time.perf_counter() - start
                              ) * 1000

                # 用于测试命中缓存
                # result = registry.execute(
                #     "get_stock",
                #     '{"sku":"P20"}',
                #     cache=tool_cache
                # )

                print(f"{tool_name} 输出: {result}")

                tracer.add_span(
                    Span(
                        step=step + 1,
                        span_type="tool",
                        name=tool_name,
                        duration_ms=round(duration_ms, 2),
                        success=result["success"],
                        input_data={
                            "tool_call_id": call.id,
                            "arguments": call.function.arguments
                        },
                        output_data=result
                    )
                )

                # 7. 追加对应的 Tool Message
                messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": json.dumps(result, ensure_ascii=False)
                })

                print(
                    f"第 {step + 1} 轮，第 {index + 1} 次 调用工具后：{json.dumps(messages, ensure_ascii=False, indent=4)}")

            # 当本轮所有工具执行完成后，检查有没有获得新的成功结果。
            if len(tool_cache) == cache_size_before:
                no_progress_steps += 1
            else:
                no_progress_steps = 0

            # 如果连续 max_no_progress_steps 轮没有新增成功的工具结果：
            if no_progress_steps >= max_no_progress_steps:
                return "连续多轮未获得新的有效信息，任务终止。"

            # 8. 进入下一轮循环

        return "达到最大执行轮次，任务尚未完成"
    finally:
        # 任务结束后查看完整执行轨迹
        tracer.print_trace()

        summary = tracer.summary()

        cost = calculate_cost(
            summary["input_tokens"],
            summary["output_tokens"]
        )

        print(f"本次任务预估费用：{cost:.8f} 元")


def calculate_cost(
        input_tokens: int,
        output_tokens: int
):
    input_price = 0.15
    output_price = 1.5

    input_cost = input_tokens / 1_000_000 * input_price

    output_cost = output_tokens / 1_000_000 * output_price

    return input_cost + output_cost


if __name__ == "__main__":
    # run_agent_loop("你好，请简单介绍一下你自己。")
    # run_agent_loop("帮我查询P20的库存。")
    # answer = run_agent_loop(
    #     "帮我查询所有支持5G和二维扫码，"
    #     "并且库存不少于100台的产品。"
    # )

    # answer = run_agent_loop(
    #     "帮我查询P20的库存，如果库存不少于100台，"
    #     "直接告诉我库存数量；如果不足100台，"
    #     "再帮我查询P30的库存。"
    # )

    answer = run_agent_loop(
        "帮我查询P20的库存，如果库存不少于150台，"
        "直接告诉我库存数量；如果不足150台，"
        "再帮我查询P30的库存。"
    )

    print("最终回答：" + answer)
