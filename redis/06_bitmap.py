"""
第 6 课 Bitmap 位图 —— 用一个二进制位记录「是/否」,极省空间
运行: uv run python redis/06_bitmap.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("sign:1225")  # 清理本课键,保证可重复运行

# Bitmap 不是新类型,本质还是字符串,但能按「位(bit)」读写:每位是 0 或 1
# SETBIT = 设置某一位; GETBIT = 读某一位。下标从 0 开始
r.setbit("sign:1225", 1, 1)   # 1号用户签到了
r.setbit("sign:1225", 8, 1)   # 8号用户签到了
print("1号签到?", r.getbit("sign:1225", 1))  # 1 = 是
print("2号签到?", r.getbit("sign:1225", 2))  # 0 = 否

# BITCOUNT = 数一数有多少个 1(多少人签到)
print("签到总人数:", r.bitcount("sign:1225"))  # 2

# BITOP = 位运算(AND 且 / OR 或),可以算「连续两天都签到」的人
r.setbit("sign:1224", 1, 1)
r.setbit("sign:1224", 8, 0)
r.bitop("AND", "sign:连续两天", "sign:1224", "sign:1225")
print("连续两天签到人数:", r.bitcount("sign:连续两天"))  # 1

# ==================== 用在哪(场景讲透) ====================
# 场景:用户签到 / 某天是否活跃。
#   问题:1 亿用户,某天谁签到了?用 Set 存用户 ID,要占几十 GB。
#   解法:把「用户 ID」当作位下标,签到就把那一位设成 1。
#        1 亿个位 = 1 亿 / 8 = 1250 万字节 ≈ 12.5 MB,直接省了几千倍!
#   怎么做:
#     setbit('sign:日期', 用户ID, 1)  -> 标记签到
#     getbit('sign:日期', 用户ID)     -> 查某人签没签
#     bitcount('sign:日期')           -> 今天多少人签到
#     bitop('AND', 结果key, 两天key)  -> 连续两天都签到的人(做签到奖励)
#   记住一句:适合「每个人只有 是/否 两种状态」且「人数特别多」的统计。

print("\n词根: BIT=位  SETBIT=设位  GETBIT=读位  BITCOUNT=数1的个数  BITOP=位运算")
