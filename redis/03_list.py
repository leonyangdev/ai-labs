"""
第 3 课 List 列表 —— 一根两头都能进出的管子(有序、可重复)
运行: uv run python redis/03_list.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("queue")  # 清理本课键,保证可重复运行

# L=Left左  R=Right右; PUSH=塞入  POP=弹出
r.rpush("queue", "A", "B")   # 从右塞入(排到队尾)
r.lpush("queue", "Z")        # 从左塞入(插到队首)
print("lrange 全部:", r.lrange("queue", 0, -1))  # LRANGE=按范围取; 0,-1 是全部

print("lpop:", r.lpop("queue"))   # 从左弹出一个
print("rpop:", r.rpop("queue"))   # 从右弹出一个
print("llen:", r.llen("queue"))   # LLEN = 长度

# BLPOP = Blocking LPOP: 列表空就等着,有人放东西才返回(做队列用)
# 想试就取消下一行注释(会阻塞5秒,可另开终端 rpush "queue" "X")
# print("blpop:", r.blpop("queue", timeout=5))

print("\n用在哪: 消息队列、最新动态(新内容塞最前)、任务队列")
print("词根: L=Left  R=Right  PUSH=塞入  POP=弹出  B=Blocking阻塞")
