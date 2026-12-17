"""
第 2 课 Hash 哈希 —— 一个 key 存一张表(适合存对象)
运行: uv run python redis/02_hash.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("user:1")  # 清理本课键,保证可重复运行

# HSET = Hash SET 存字段; HGET = 取一个字段
r.hset("user:1", "name", "小明")                        # 设一个字段
r.hset("user:1", mapping={"age": "18", "city": "北京"}) # 一次设多个
print("hget name:", r.hget("user:1", "name"))
print("hgetall:", r.hgetall("user:1"))   # HGETALL = 取整个对象

# HMGET = 取多个字段; M = Multiple 多个
print("hmget:", r.hmget("user:1", ["name", "age"]))

# HEXISTS = 字段在不在; HDEL = 删字段; HINCRBY = 数值字段加数字
print("hexists:", r.hexists("user:1", "city"))  # 1=在
print("hdel city:", r.hdel("user:1", "city"))
print("hincrby age +1:", r.hincrby("user:1", "age", 1))

print("\n用在哪: 存用户信息、购物车(商品id:数量)、配置,能只改一个字段")
print("词根: H=Hash  M=Multiple多个  INCR=增加  BY=按多少")
