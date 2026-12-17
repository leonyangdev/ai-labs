# ==============================================================================
# TCP Socket：本机回环上的"服务端 + 客户端"
# 用 127.0.0.1 + 系统分配的随机端口，不访问外网，跑完自动关闭
#
# 关键概念：
#   AF_INET = IPv4，SOCK_STREAM = TCP（可靠、面向连接、字节流）
#   bind  → 绑定地址端口；listen → 进入监听；accept → 取出一个已完成握手的连接
#   connect → 三次握手；sendall/recv → 收发字节
# ==============================================================================

import socket
import threading

HOST = "127.0.0.1"


def run_server(port_box: list, ready: threading.Event):
    # socket 也是"有 close() 的资源"，with 保证无论怎么退出都会释放
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # 端口可快速复用
        srv.bind((HOST, 0))  # 端口写 0 = 让操作系统分配一个空闲端口
        srv.listen(1)        # backlog：还没被 accept 的连接排队长度
        srv.settimeout(5)    # 防止 accept 永远阻塞（真实服务通常不设或设很长）

        port_box.append(srv.getsockname()[1])
        ready.set()  # 通知主线程"端口已就绪，可以连了"
        print(f"[server] 监听 {srv.getsockname()}")

        conn, addr = srv.accept()  # 阻塞，直到有客户端连进来
        with conn:
            print(f"[server] 客户端地址: {addr}")
            data = conn.recv(1024)  # 返回 bytes；recv 不保证一次收全
            print(f"[server] 收到 {len(data)} 字节: {data!r}")
            conn.sendall(b"ACK: " + data)  # sendall 负责把整段发完
        print("[server] 连接关闭")


print("=== TCP 一次完整往返 ===")
port_box: list = []
ready = threading.Event()
server_thread = threading.Thread(target=run_server, args=(port_box, ready), daemon=True)
server_thread.start()

ready.wait(5)  # 等 server 绑定好端口
with socket.create_connection((HOST, port_box[0]), timeout=5) as client:
    client.sendall("你好，我是客户端".encode("utf-8"))
    reply = client.recv(1024)
    print(f"[client] 收到回复: {reply.decode('utf-8')!r}")

server_thread.join(5)


# ------------------------------------------------------------------------------
# 坑 1：TCP 是"字节流"，没有消息边界 —— 这就是粘包 / 半包
# ------------------------------------------------------------------------------
# 一次 send 的数据，对端可能分两次 recv 收到；两次 send 也可能被一次 recv 读走。
# 想要"一条一条消息"，必须自己定协议，常见两种：
#   长度前缀（推荐）：先发 4 字节表示正文长度，再发正文
#   分隔符：每条消息以 \n 结尾，读取时按行切
print("\n=== 自定义协议：长度前缀 ===")


def pack(msg: str) -> bytes:
    body = msg.encode("utf-8")
    return len(body).to_bytes(4, "big") + body  # 4 字节长度 + 正文


def unpack_head(header: bytes) -> int:
    return int.from_bytes(header, "big")


packet = pack("你好")
print(f"  完整报文: {packet!r}")
print(f"  前 4 字节（长度）: {packet[:4].hex()} -> {unpack_head(packet[:4])}")
print(f"  正文: {packet[4:].decode('utf-8')!r}")

# 真实服务端的收包逻辑长这样（示意）：
#   header = recv_exact(conn, 4)
#   body = recv_exact(conn, int.from_bytes(header, "big"))


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """循环 recv 直到凑够 n 字节，解决半包问题"""
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:  # 对端关闭
            raise ConnectionError("连接在收满数据前关闭")
        buf += chunk
    return buf


# ------------------------------------------------------------------------------
# 坑 2 与常见配置
# ------------------------------------------------------------------------------
# ① 一定设 timeout，否则 recv/accept 可能永久阻塞
# ② bind 用 "0.0.0.0" 表示监听所有网卡（外网可访问），"127.0.0.1" 只允许本机
# ③ 端口 0~1023 是系统保留端口；0 交给系统分配；常用业务端口 8000/8080/3306
# ④ 关闭顺序：先 shutdown(SHUT_WR) 再 close，能避免对端收不到尾包（本例够简单，省略）
# ⑤ 排错命令：lsof -i :端口号   /   netstat -an | grep 端口
print("\n完成：TCP 往返 + 长度前缀协议演示结束")