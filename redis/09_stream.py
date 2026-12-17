"""
第 9 课 Stream 流 —— 正经的消息队列(消息有 ID、能确认、不丢消息)
运行: uv run python redis/09_stream.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("orders")  # 清理本课键,保证可重复运行

# XADD = 添加一条消息。'*' 表示让 Redis 自动生成消息 ID(时间戳-序号)
msg1 = r.xadd("orders", {"order": "A001", "amount": "99"}, id="*")
print("消息ID示例:", msg1)  # 形如 1713379200000-0
r.xadd("orders", {"order": "A002", "amount": "128"}, id="*")

# XLEN = 消息条数
print("消息条数:", r.xlen("orders"))

# XRANGE = 按 ID 范围读消息,'-' 到 '+' 表示全部
print("全部消息:", r.xrange("orders", "-", "+"))

# XGROUP CREATE = 创建消费者组; id=0 表示从头读
r.xgroup_create("orders", "g1", id="0")

# XREADGROUP = 以组成员身份读消息; '>' 表示读新消息
msgs = r.xreadgroup("g1", "consumer-1", {"orders": ">"}, count=2)
print("读到消息:", msgs)

# XACK = 确认「这条我处理完了」。不确认的会留在 XPENDING(待处理列表)
if msgs:
    for msg_id, _ in msgs[0][1]:
        print("xack 确认:", msg_id, "->", r.xack("orders", "g1", msg_id))
print("待处理 XPENDING:", r.xpending("orders", "g1"))

# ==================== 用在哪(场景讲透) ====================
# 场景:正经的消息队列——订单创建后异步发短信、扣库存、发通知。
#   为什么不用第 3 课的 List?
#     List 的 blpop 把消息「弹出就没了」,消费者一崩,消息就丢了。
#     Stream 更靠谱:消息有唯一 ID、支持「消费者组」多人分工、
#     处理完要 XACK 确认,没确认的消息留在 pending 里,崩了能重新处理。
#   核心概念:
#     - 消息 ID:自动是「毫秒时间戳-序号」,全局有序,不会重复
#     - 消费者组(group):一群消费者分工,每条消息只发给组内一个人
#     - ACK(确认):处理完说一声,消息才算真正完成
#     - pending(待处理):已读但没确认的,消费者挂了可以重新认领(XCLAIM)
#   怎么做:
#     xadd('stream', {'订单':...})                     -> 发消息
#     xgroup_create('stream','组名',id='0')            -> 建消费者组
#     xreadgroup('组名','消费者A', {'stream':'>'})      -> 组内读消息
#     xack('stream','组名', 消息ID)                     -> 确认处理完
#   一句话:List 是「能用的队列」,Stream 是「不丢消息、能确认的队列」。

print("\n词根: X=Stream命令前缀  ADD=添加  READ=读  ACK=acknowledge确认  PENDING=待处理  GROUP=组")
