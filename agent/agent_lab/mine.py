from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from agent_loop import run_agent_loop


class AgentReply(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        str_strip_whitespace=True
    )

    status: Literal[
        "answer",
        "no_match",
        "unknown",
        "clarify"
    ]

    skus: list[str]

    text: str = Field(min_length=1)


"""你只需要从这个入口接入自己的实现。可将不同天的实现放在不同模块，再在这里切换。"""


def handle(event: dict, thread_id: str) -> dict:
    """
    同一测试内的多个事件沿用相同 thread_id。不同测试的会话相互独立。
    顾客消息形如 {"kind": "user", "text": "P20 有多少销售现货？"}
    训练用操作员事件形如 {"kind": "review", "approved": True}
    由外部测试程序发送 review。不要把用户的自然语言或模型输出当作审批事件。

    返回示意（仅表示格式）：
    {"status": "answer", "skus": ["示例型号"], "sources": ["资料编号"], "text": "给用户的回复"}
    status 取 answer、no_match、unknown、clarify、pending、rejected、blocked 或 created。
    skus 表示最终选中或正在讨论的型号。sources 只填实际引用的文档编号。
    """

    # 1. 校验事件类型
    if event.get("kind") != "user":
        raise ValueError("Day 1 只处理用户消息")

    # 2. 获取用户问题
    question = event["text"]

    # 3. 调用自己实现的 Agent
    result = run_agent_loop(question)

    # 判断 Agent 是否正常执行完成
    if result.status != "success":
        raise RuntimeError(
            f"{result.status}: {result.answer}"
        )

    # 4. 解析并验证最终回答
    reply = AgentReply.model_validate_json(result.answer)

    # 5. 业务一致性校验
    if reply.status == "no_match" and reply.skus:
        raise ValueError("无匹配时型号列表应为空")

    # 6. 构建统一返回结果
    return {
        **reply.model_dump(),
        "sources": []
    }

    # raise NotImplementedError("在这里接入你自己写的 Agent。第一天先跑 01 至 04。")


if __name__ == "__main__":
    event = {
        "kind": "user",
        "text": (
            "要5G、专用二维扫码头，"
            "同一型号销售现货至少150台。"
            "哪些符合？"
        )
    }

    result = handle(
        event=event,
        thread_id="test_001"
    )

    print("========= 最终业务结果 =========")

    print(result)
