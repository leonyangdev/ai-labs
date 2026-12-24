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
    raise NotImplementedError("在这里接入你自己写的 Agent。第一天先跑 01 至 04。")
