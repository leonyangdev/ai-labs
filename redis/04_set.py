"""
第 4 课 Set 集合 —— 自动去重的袋子,还能算交并差(无序、不重复)
运行: uv run python redis/04_set.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("u1", "u2")  # 清理本课键,保证可重复运行

# SADD = 加成员(重复的自动忽略); SMEMBERS = 看全部
r.sadd("u1", "篮球", "音乐", "编程")
r.sadd("u1", "篮球")  # 重复,不会再加
print("smembers:", r.smembers("u1"))

# SISMEMBER = 是不是成员; SCARD = 元素个数
# CARD = CARDinality 基数(集合元素的个数),这个词很多人不认识
print("sismember 音乐:", r.sismember("u1", "音乐"))  # 1=在
print("scard 个数:", r.scard("u1"))

# SREM = 移除
r.srem("u1", "篮球")
print("srem 后:", r.smembers("u1"))

# 集合运算(Set 的杀手锏): INTER=交集 UNION=并集 DIFF=差集
r.sadd("u2", "音乐", "旅游")
print("交集 sinter(共同爱好):", r.sinter("u1", "u2"))
print("并集 sunion(所有爱好):", r.sunion("u1", "u2"))
print("差集 sdiff(u1独有):", r.sdiff("u1", "u2"))

print("\n用在哪: 去重、共同好友(交集)、抽奖(SPOP随机弹)、标签、黑白名单")
print("词根: S=Set  CARD=Cardinality基数  INTER=交  UNION=并  DIFF=差")
