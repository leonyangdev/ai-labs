# ==============================================================================
# UDP Socket：无连接的数据报
# SOCK_DGRAM 对应 UDP：不握手、不保证到达/顺序、一次一个完整报文
# 适合 DNS、日志上报、监控打点、音视频这类"丢一点没关系"的场景
# ==============================================================================

import socket

HOST = "127.0.0.1"

print("=== UDP 一次往返 ===")

# 服务端：绑定端口即可，不需要 listen/accept
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
    server.bind((HOST, 0))
    server.settimeout(5)
    port = server.getsockname()[1]
    print(f"[server] 绑定 {HOST}:{port}")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(5)

        # 客户端：sendto 直接带上目标地址，没有"建立连接"这一步
        client.sendto("ping".encode("utf-8"), (HOST, port))
        print("[client] 已发送 ping（不握手、不确认）")

        # 服务端：recvfrom 一次取一个完整报文，同时拿到对端地址
        data, addr = server.recvfrom(2048)
        print(f"[server] 收到 {data!r}，来自 {addr}")
        server.sendto(b"pong", addr)  # 用对端地址回包

        reply, _ = client.recvfrom(2048)
        print(f"[client] 收到回复 {reply!r}")


# ------------------------------------------------------------------------------
# TCP vs UDP 对比
# ------------------------------------------------------------------------------
#                 TCP                        UDP
#   连接        需要三次握手               无连接，直接发
#   可靠性      不丢、不重、保序          可能丢包、乱序、重复
#   消息边界    无（字节流，要自己拆包）  有（一次一个数据报）
#   速度/开销   较慢、头部大              快、头部小
#   典型用途    HTTP/SSH/数据库            DNS/日志/音视频/游戏状态同步
#
# 选型：数据不能错 → TCP；实时性优先、偶尔丢包可接受 → UDP
#
# 注意：UDP 单包有大小上限（IPv4 约 64KB，实际建议 1400 字节内避免 IP 分片），
#      超过就要自己在应用层分片，这也是 DNS 改用 TCP 传大响应的原因。