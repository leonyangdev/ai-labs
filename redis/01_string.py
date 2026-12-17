"""
第 1 课 String 字符串 —— 一个 key 存一个值
运行: uv run python redis/01_string.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("name", "views", "code", "lock")  # 清理本课键,保证可重复运行

# 1. 最基本的：存(set) 和 取(get)
r.set("name", "小明")          # SET = 设置
print("get:", r.get("name"))   # GET = 获取 -> '小明'

# set 会覆盖旧值
r.set("name", "小红")
print("覆盖后:", r.get("name"))

# 2. 一次存多个、取多个：M = Multiple（多个）
r.mset({"a": "1", "b": "2"})
print("mget:", r.mget(["a", "b"]))   # -> ['1', '2']

# 3. 数字加减：INCR = increase(增加), DECR = decrease(减少)
r.set("views", "10")
print("incr:", r.incr("views"))        # +1 -> 11
print("decr:", r.decr("views"))        # -1 -> 10
print("incrby:", r.incrby("views", 5)) # +5 -> 15 (BY = 按多少)

# 4. 过期时间：EXPIRE = 过期, TTL = Time To Live(还能活几秒)
r.set("code", "9527", ex=60)  # 60 秒后自动删除
print("ttl:", r.ttl("code"))  # -> 60

# 5. 不存在才设置：NX = Not eXists（这就是分布式锁的原理）
print("nx 第一次:", r.set("lock", "我", nx=True))  # True  拿到锁
print("nx 第二次:", r.set("lock", "我", nx=True))  # None  锁被占了

print("\n用在哪: 缓存数据、阅读量/点赞计数、验证码过期、分布式锁")
