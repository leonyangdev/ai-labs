"""第一课 | 谁来决定下一步？
Python 3.9+，只用标准库。请用虚构的订单练习。

在 PyCharm 直接运行，先由你扮演模型。每次运行处理一个问题。
命令行也可以指定问题，例如 python3 warmup.py "订单 1002 到哪了？"

换成模型决策时，使用支持工具调用的 Chat Completions 兼容服务。
在 PyCharm 的运行配置中填入环境变量，或在本机终端中设置它们。
    AGENT_BASE_URL   服务的 API 根地址，通常以 /v1 结尾，不含 /chat/completions
    AGENT_MODEL      该服务提供的模型名
    AGENT_API_KEY    服务所需的密钥，本地免认证服务可留空
程序参数填 --live，或运行 python3 warmup.py --live "订单 1001 到哪了？"
只有 --live 模式会将问题、工具说明和执行结果发给配置的服务，可能产生费用。
"""

import argparse
import json
import os
from urllib import error, request

# ① 两个只读工具。工具只报告事实，不指定下一步。
def get_order(order_id):
    orders = {
        "1001": {"状态": "已发货", "运单号": "SF8026"},
        "1002": {"状态": "待发货"},
    }
    return orders.get(order_id, {"错误": "未找到订单，请核对订单号"})


def get_tracking(tracking_no):
    tracking = {"SF8026": {"最新进度": "已到深圳坪山营业点，正在派送"}}
    return tracking.get(tracking_no, {"错误": "没有这张运单的记录"})


# 工具名 -> (本地函数, 参数名, 给模型看的说明)
TOOLS = {
    "get_order": (get_order, "order_id", "用订单号查发货状态和可能存在的运单号"),
    "get_tracking": (get_tracking, "tracking_no", "用运单号查最新物流进度"),
}

PROMPT = """你是电商客服。按用户需要选择工具，只用用户或工具提供的编号。
区分订单号和运单号，不能把订单号当运单号。缺必要信息时直接追问。
只依据查询结果简短回答。没有记录就说明情况，不猜测位置或送达日期。"""


# ② 先读这里。在 decision = decide(...) 和 messages.append(...) 处打断点。
def run_agent(question, decide, max_rounds=5):
    messages = [{"role": "system", "content": PROMPT},
                {"role": "user", "content": question}]

    for step in range(1, max_rounds + 1):
        print(f"\n第 {step} 轮")
        decision = decide(messages)               # 本轮决策来自你或模型
        messages.append(decision)                 # 记下它提出的调用或回答
        calls = decision.get("tool_calls") or []
        if not calls:
            return decision.get("content") or "本轮没有收到有效回答。"

        for call in calls:
            result = execute(call["function"])    # 真正执行工具的是 Python
            print("  工具返回 →", result)
            messages.append({"role": "tool", "tool_call_id": call["id"],
                             "content": result})  # 下一轮可以看到这份结果

    return "达到轮次上限，任务还没有完成。请检查最后一次工具调用。"


# ③ 只允许执行已注册的工具，参数不对也会反馈给决策者。
def execute(function):
    name, raw = function["name"], function["arguments"]
    print(f"  请求调用 → {name}({raw})")
    if name not in TOOLS:
        return "错误：工具不存在。"
    fn, param, _ = TOOLS[name]
    try:
        args = json.loads(raw)
    except (ValueError, TypeError):
        return "错误：工具参数需要使用 JSON。"
    if (not isinstance(args, dict) or set(args) != {param}
            or not isinstance(args[param], str) or not args[param].strip()):
        return f"错误：请只传入非空字符串参数 {param}。"
    return json.dumps(fn(args[param].strip()), ensure_ascii=False)


# ④ 手动决策。你看到工具输出后，自己决定下一步。这里没有调用模型。
def human_decide(messages):
    choices = {str(i): name for i, name in enumerate(TOOLS, 1)}
    for key, name in choices.items():
        print(f"  {key}  {TOOLS[name][2]}")
    print("  0  给出最终回答或追问")
    while True:
        choice = input("输入序号和参数，用空格分开 > ").strip().split(maxsplit=1)
        if len(choice) == 2 and choice[0] in ("0", *choices):
            break
        print("例如输入「1 1001」查询订单，或输入「0 请提供订单号」结束。")
    key, value = choice
    if key == "0":
        return {"role": "assistant", "content": value}
    name = choices[key]
    args = json.dumps({TOOLS[name][1]: value}, ensure_ascii=False)
    call = {"id": f"call_{len(messages)}", "type": "function",
            "function": {"name": name, "arguments": args}}
    return {"role": "assistant", "content": None, "tool_calls": [call]}


# ⑤ 模型决策。初学时可以先跳过这一段，它只负责格式转换和网络请求。
def model_decide(messages):
    base = os.getenv("AGENT_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("AGENT_MODEL", "").strip()
    if not base or not model:
        raise SystemExit("请配置 AGENT_BASE_URL 和 AGENT_MODEL，设置方法见文件顶部。")
    schemas = []
    for name, (_, param, description) in TOOLS.items():
        parameters = {"type": "object", "properties": {param: {"type": "string"}},
                      "required": [param], "additionalProperties": False}
        schemas.append({"type": "function", "function": {
            "name": name, "description": description, "parameters": parameters}})
    payload = {"model": model, "messages": messages, "tools": schemas}
    headers = {"Content-Type": "application/json"}
    if key := os.getenv("AGENT_API_KEY"):
        headers["Authorization"] = f"Bearer {key}"
    try:
        req = request.Request(base + "/chat/completions", json.dumps(payload).encode(), headers)
        with request.urlopen(req, timeout=60) as response:
            return json.load(response)["choices"][0]["message"]
    except error.HTTPError as exc:
        raise SystemExit(f"服务返回 HTTP {exc.code}，请检查地址、鉴权、模型名和工具调用支持。")
    except (OSError, ValueError, KeyError, TypeError, IndexError) as exc:
        raise SystemExit(f"无法获取模型回复（{type(exc).__name__}），请检查服务和接口格式。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="单次订单咨询练习")
    parser.add_argument("--live", action="store_true", help="使用已配置的真实模型")
    parser.add_argument("question", nargs="?", help="本次练习的问题")
    options = parser.parse_args()
    if options.live:
        print("模型模式 | 问题和工具结果将发送到你配置的服务。")
    else:
        print("手动模式 | 你来扮演模型。每轮选一次动作，Python 帮你执行。")
    question = options.question or input("顾客问题（回车使用「订单 1001 到哪了？」）> ").strip()
    question = question or "订单 1001 到哪了？"
    print("顾客 →", question)
    print("客服 →", run_agent(question, model_decide if options.live else human_decide))


# 动手题
# 1. 换成 1002，再试「我的快递到哪了？」和「帮我查运单 SF8026」。
#    每次先预测需要调用几次工具。可以一次也不调吗？
# 2. 把 1001 改为待发货并删掉运单号，保持问题不变，观察应该在哪里停止。
# 3. 新增 get_eta(tracking_no)，用虚构数据返回预计送达时间，并在 TOOLS 注册。
#    让顾客问「订单 1001 预计几点到？」。尝试完全不改 run_agent。
# 4. 合上示例，从空白文件重写 run_agent。用同一批问题检查结果。
