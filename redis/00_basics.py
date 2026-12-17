"""
第 0 课 通用命令 —— 不管什么类型都能用
运行: uv run python redis/00_basics.py
"""
import redis

# decode_responses=True: 返回字符串,而不是字节 b'xxx'（学习时强烈建议开）
r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("name", "code", "b:u1", "b:u2")  # 清理本课键,保证可重复运行

print("ping:", r.ping())  # 测试连接,通了返回 True

# 先存个值(SET/GET 下一课细讲)
r.set("name", "Alice")
print("get:", r.get("name"))

# EXISTS = 存在吗; TYPE = 什么类型
print("exists:", r.exists("name"))  # 1=有 0=没有
print("type:", r.type("name"))      # string

# DEL = delete 删除
print("delete:", r.delete("name"))  # 1=删掉了

# EXPIRE = 过期时间; TTL = Time To Live 还能活几秒（验证码/缓存靠它自动失效）
r.set("code", "9527", ex=10)   # ex=10 表示 10 秒后自动删除
print("ttl:", r.ttl("code"))    # 剩余秒数; -1=永不过期 -2=不存在

# PERSIST = 取消过期,改成永不过期
r.persist("code")
print("ttl after persist:", r.ttl("code"))  # -1

# 找键: 生产环境用 SCAN,别用 KEYS *(数据多会卡住服务器)
r.set("b:u1", "a")
r.set("b:u2", "b")
cursor, keys = r.scan(0, match="b:u*")
print("scan:", keys)

print("\n用在哪: 设过期时间让验证码/缓存自动失效; SCAN 安全地找键")
print("词根: DEL=delete删除  EXISTS=存在  EXPIRE=过期  TTL=Time To Live  PERSIST=持久")
