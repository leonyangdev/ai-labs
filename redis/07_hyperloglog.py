"""
第 7 课 HyperLogLog —— 海量数据「去重计数」,只占 12KB
运行: uv run python redis/07_hyperloglog.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("uv:1225", "uv:1226", "uv:两天")  # 清理本课键,保证可重复运行

# HyperLogLog(简称 HLL)是一种「概率数据结构」:只数不重复元素有多少个,
# 不存具体元素,误差约 0.8%,但不管多少数据,固定只占 12KB。
# PFADD = 添加; PFCOUNT = 数有多少个不重复元素
r.pfadd("uv:1225", "user1", "user2", "user3")
r.pfadd("uv:1225", "user1", "user4")  # user1 重复,自动去重
print("今天独立访客数:", r.pfcount("uv:1225"))  # 4

# PFMERGE = 把多个 HLL 合并成一个(比如统计两天的总 UV)
r.pfadd("uv:1226", "user3", "user5")
r.pfmerge("uv:两天", "uv:1225", "uv:1226")
print("两天总独立访客:", r.pfcount("uv:两天"))  # 5 (重复的 user3 只算一次)

# ==================== 用在哪(场景讲透) ====================
# 场景:统计网站的 UV(独立访客)、app 日活、搜索关键词去重数。
#   问题:一个用户一天访问 100 次,UV 只能算 1 个,要去重。
#         用 Set 存用户 ID 能精确去重,但上千万用户要占几个 GB。
#   解法:HLL 专门干这个——不要「具体是谁」,只要「大概多少个」。
#         千万级数据固定 12KB,误差才 0.8%,做趋势分析完全够用。
#   怎么做:
#     pfadd('uv:日期', 用户ID)          -> 记录一次访问(内部自动去重)
#     pfcount('uv:日期')                -> 取独立访客数(估算值)
#     pfmerge('uv:总', 'uv:day1', 'uv:day2') -> 合并多天
#   注意:它是估算,可能有 1~2 个误差,且取不出具体成员。
#         要精确、要知道具体是谁 -> 用 Set;只要数量 -> 用 HLL。
#   小知识:命令为什么叫 PF?取自 HyperLogLog 发明者 Philippe Flajolet 的姓氏缩写。

print("\n词根: PF=发明者Flajolet缩写  PFADD=添加  PFCOUNT=计数  PFMERGE=合并")
