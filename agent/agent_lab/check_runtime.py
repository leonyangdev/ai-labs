"""Day 1 / 4.4。放在 agent_lab 下执行 uv run python check_runtime.py。
按本课约定测试同步 run_agent_loop、ToolRegistry 和 AgentResult。
不修改项目文件。模型的回复均为测试输入，不评价真实模型的选型能力。
"""
import io
import json
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from unittest.mock import Mock, patch

from pydantic import BaseModel, ConfigDict

# 在导入业务模块前替换 SDK 客户端。即使误调用 SDK 也不会计费。
with patch("openai.OpenAI") as sdk, patch("dotenv.load_dotenv"):
    sdk.return_value.chat.completions.create.side_effect = AssertionError("应通过 call_llm 调用模型")
    import agent_loop as agent
    from tool_registry import Tool


class Function(BaseModel):
    name: str
    arguments: str


class Call(BaseModel):
    id: str
    function: Function
    type: str = "function"


class Message(BaseModel):
    role: str = "assistant"
    content: str = ""
    tool_calls: list[Call] | None = None


class Choice(BaseModel):
    message: Message
    finish_reason: str


class Usage(BaseModel):
    prompt_tokens: int = 10
    completion_tokens: int = 5
    total_tokens: int = 15


class Response(BaseModel):
    choices: list[Choice]
    model: str = "offline-fixture"
    usage: Usage = Usage()


def call(call_id, sku=None, name="get_stock"):
    args = {} if sku is None else {"sku": sku}
    return Call(id=call_id, function=Function(name=name, arguments=json.dumps(args)))


def respond(*calls, content="", reason=None):
    msg = Message(content=content, tool_calls=list(calls) or None)
    reason = reason or ("tool_calls" if calls else "stop")
    return Response(choices=[Choice(message=msg, finish_reason=reason)])


def answer():
    return respond(content='{"status":"answer","skus":["P20"],"text":"已查询 P20。"}')


class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.stock = agent.registry.get_tool("get_stock")

    def replay(self, *responses):
        """固定每轮模型响应，保存发送前的消息快照，防止后续 append 改变历史。"""
        self.requests.clear()

        def fake_llm(messages, tools):
            i = len(self.requests)
            self.requests.append((deepcopy(messages), deepcopy(tools)))
            self.assertLess(i, len(responses), "模型调用次数超过预期")
            return responses[i]

        with patch.object(agent, "call_llm", side_effect=fake_llm), redirect_stdout(io.StringIO()):
            return agent.run_agent_loop("查询 P20 的相关信息")

    def feedback(self):
        """对照上一条 assistant 的 ID，逐个检查工具结果，不依赖回填顺序。"""
        messages = self.requests[-1][0]
        pos = max(i for i,m in enumerate(messages) if m["role"] == "assistant")
        expected = [c["id"] for c in messages[pos]["tool_calls"]]
        rows = messages[pos+1:]
        self.assertTrue(all(m["role"] == "tool" for m in rows))
        self.assertCountEqual([m["tool_call_id"] for m in rows], expected)
        return {m["tool_call_id"]: json.loads(m["content"]) for m in rows}

    def test_01_new_tool(self):
        """新增只读工具，检查 Schema、动态分发和结果回填。"""
        class NetworkArgs(BaseModel):
            model_config = ConfigDict(strict=True, extra="forbid")
            sku: str

        fn = Mock(return_value={"sku": "P20", "network": "5G"})
        with patch.dict(agent.registry.tools):
            agent.registry.register(Tool(name="get_network", description="查询网络制式",
                                         function=fn, args_schema=NetworkArgs))
            self.replay(respond(call("a","P20","get_network")), answer())
            self.assertIn("get_network", [s["function"]["name"] for s in self.requests[0][1]])
            fn.assert_called_once_with(sku="P20")
            self.assertEqual(self.feedback()["a"]["data"]["network"], "5G")

    def test_02_mixed_calls(self):
        """中间一项缺少参数，另外两项仍须返回并正确配对。"""
        self.replay(respond(call("a","P20"), call("b"), call("c","P30")), answer())
        results = self.feedback()
        self.assertEqual(results["b"]["error"], "INVALID_ARGUMENTS")
        self.assertEqual(results["a"]["data"]["sku"], "P20")
        self.assertEqual(results["c"]["data"]["sku"], "P30")

    def test_03_timeout_retries(self):
        """模拟工具连续抛出超时异常。跳过真实等待，检查重试次数。"""
        fn = Mock(side_effect=TimeoutError("模拟库存服务超时"))
        with patch.object(self.stock, "function", fn), patch.object(self.stock, "max_retries", 2), \
                patch("tool_registry.time.sleep"), redirect_stdout(io.StringIO()):
            result = agent.registry.execute("get_stock", '{"sku":"P20"}')
        self.assertEqual(fn.call_count, 3)
        self.assertEqual(result["error"], "SERVICE_UNAVAILABLE")

    def test_04_repeat(self):
        """同一任务重复成功查询只执行一次，连续两轮无进展则退出。"""
        fn = Mock(wraps=self.stock.function)
        with patch.object(self.stock, "function", fn):
            result = self.replay(*(respond(call(str(i),"P20")) for i in range(8)))
            self.assertEqual(fn.call_count, 1, "检查缓存键以及缓存是否在循环外创建")
            self.assertEqual(result.status, "no_progress")
            self.assertEqual(len(self.requests), 3, "本课示例设置连续两轮无进展退出")

    def test_05_bad_output(self):
        """模型声明结束，但内容不满足 AgentReply。"""
        result = self.replay(respond(content="库存有很多"))
        self.assertEqual(result.status, "invalid_output")

    def test_06_trace(self):
        """两次模型响应各 15 Token，任务合计 30。"""
        result = self.replay(respond(call("a","P20")), answer())
        self.assertEqual(result.status, "success")
        self.assertTrue(result.trace_id)
        self.assertEqual(result.total_tokens, 30)
        self.assertGreaterEqual(result.duration_ms, 0)

    def test_07_deadline(self):
        """模拟已过截止时间。验证进循环前的检查，不验证强制取消阻塞调用。"""
        clock = Mock()
        clock.monotonic.side_effect = [0.0] + [1_000_000.0] * 20
        # 仅替换 agent_loop.time，不修改解释器的系统时钟。
        import time
        clock.perf_counter = time.perf_counter
        with patch.object(agent, "time", clock):
            result = self.replay(answer())
        self.assertEqual(result.status, "timeout")
        self.assertEqual(len(self.requests), 0, "任务过期后仍调用了模型")


if __name__ == "__main__":
    unittest.main(verbosity=2)
