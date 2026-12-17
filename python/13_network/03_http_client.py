# ==============================================================================
# HTTP 客户端：用标准库 urllib 发请求
# 为了不依赖外网，这里先在本机起一个 http.server 当接口，再真发 HTTP 请求
# HTTP 本质是"跑在 TCP 上的文本协议"：请求行 / 请求头 / 空行 / 请求体
# ==============================================================================

import json
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlencode


class DemoHandler(BaseHTTPRequestHandler):
    """一个最小的后端：GET 回显路径，POST 回显请求体，/missing 返回 404"""

    def _send(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/missing"):
            self._send(404, {"error": "not found", "path": self.path})
            return
        self._send(200, {"method": "GET", "path": self.path})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8")
        self._send(200, {"method": "POST", "received": raw})

    def log_message(self, fmt, *args):
        """关掉默认的访问日志，让输出干净些"""
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler)  # 0 = 随机端口
port = server.server_address[1]
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{port}"
print(f"=== 本地测试服务已启动: {base} ===")


# ------------------------------------------------------------------------------
# 1. GET：参数用 urlencode 处理（中文 / 特殊字符必须编码）
# ------------------------------------------------------------------------------
print("\n=== 1. GET ===")
query = urlencode({"name": "小明", "page": 2})  # name=%E5%B0%8F%E6%98%8E&page=2
with urllib.request.urlopen(f"{base}/hello?{query}", timeout=5) as resp:
    print(f"状态码      : {resp.status}")
    print(f"Content-Type: {resp.headers['Content-Type']}")
    print(f"响应体      : {resp.read().decode('utf-8')}")


# ------------------------------------------------------------------------------
# 2. POST：data 传 bytes，headers 里说明格式
# ------------------------------------------------------------------------------
print("\n=== 2. POST ===")
body = json.dumps({"text": "你好"}, ensure_ascii=False).encode("utf-8")
req = urllib.request.Request(
    f"{base}/echo",
    data=body,
    method="POST",
    headers={"Content-Type": "application/json"},
)
with urllib.request.urlopen(req, timeout=5) as resp:
    print(f"响应体: {resp.read().decode('utf-8')}")


# ------------------------------------------------------------------------------
# 3. 错误处理：4xx / 5xx 会抛 HTTPError，不是返回普通响应
# ------------------------------------------------------------------------------
print("\n=== 3. 错误处理 ===")
try:
    urllib.request.urlopen(f"{base}/missing", timeout=5)
except urllib.error.HTTPError as e:
    print(f"HTTPError: {e.code} {e.reason}")
    print(f"错误响应体: {e.read().decode('utf-8')}")
except urllib.error.URLError as e:
    print(f"网络层错误（连不上/超时）: {e.reason}")


server.shutdown()
print("\n本地服务已关闭")


# ------------------------------------------------------------------------------
# 4. 实际项目里更常用 requests（第三方库，用法更省事）
# ------------------------------------------------------------------------------
#   import requests
#
#   r = requests.get(url, params={"q": "x"}, timeout=5)
#   r.raise_for_status()        # 4xx/5xx 直接抛异常
#   data = r.json()             # 自动解析 JSON
#
#   r = requests.post(url, json={"text": "你好"}, timeout=5)
#   r = requests.get(url, headers={"Authorization": "Bearer xxx"})
#
#   session = requests.Session()   # 复用连接池 + 保存 cookie
#
# urllib 与 requests 的关系：requests 底层也是这套 HTTP + socket，
# 只是把编码、连接池、超时、JSON、重试等细节都封装好了。
#
# 其他要点：
#   ① 一定要设 timeout，否则可能永久卡住
#   ② 生产代码要对 429/5xx 做重试（带退避），见 09_concurrency/01_threading.py 的思路
#   ③ 大量并发请求用 httpx / aiohttp 的异步版本，配合 08_async 的并发写法