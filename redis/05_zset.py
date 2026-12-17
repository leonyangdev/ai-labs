"""
第 5 课 ZSet 有序集合 —— 每个成员带一个分数,按分数排队
运行: uv run python redis/05_zset.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("rank")  # 清理本课键,保证可重复运行

# ZADD = ZSet ADD 加成员+分数。Z 前缀表示「有序集合」
r.zadd("rank", {"小明": 100, "小红": 90, "小刚": 95})

# ZRANGE = 按名次取一段。withscores=True 连分数一起取
print("升序(分数低到高):", r.zrange("rank", 0, -1, withscores=True))
print("降序(分数高到低):", r.zrange("rank", 0, -1, desc=True, withscores=True))

# ZSCORE = 查某人分数; ZRANK = 查名次(从0开始)
print("zscore 小明:", r.zscore("rank", "小明"))
print("zrank 小红:", r.zrank("rank", "小红"))

# ZINCRBY = 给分数加分; ZREM = 移除成员
print("zincrby 小红+20:", r.zincrby("rank", 20, "小红"))
print("zrem 小刚:", r.zrem("rank", "小刚"))
print("最终排行榜:", r.zrange("rank", 0, -1, desc=True, withscores=True))

print("\n用在哪: 排行榜、延迟队列(分数存时间戳)、按权重排序")
print("词根: Z=有序集合前缀  SCORE=分数  RANK=名次  BY=按多少")
