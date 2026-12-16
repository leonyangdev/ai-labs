"""
    1. List 列表
"""

documents = ["doc1", "doc2", "doc3"]
documents.append("doc4")
documents.extend(["doc5", "doc6"])
documents.insert(0, "doc0")

print(documents)

documents.remove("doc2")
print(documents)

documents.pop() # 默认移除最后一个元素
print(documents)

documents.pop(0) # 移除指定 index 的元素
print(documents)

# 列表排序
results = [
    {"id": 1, "score": 0.82},
    {"id": 2, "score": 0.95},
    {"id": 3, "score": 0.76},
]

results.sort(key=lambda x: x["score"], reverse=True)

print(results)


# ==============================================================================

"""
    2. Tuple 元组，元组是一种不可变序列
    元组本身不可修改，但元组内部引用的可变对象仍然可以修改。
"""


point = (10, 20)
print(type(point))

x, y = point
print(x, y)
print(f"元组按下标取值：{point[0]}, {point[1]}, {point[0:2]}")

def retrieve():
    return ["doc1", "doc2", "doc3"], 0.95

print(type(retrieve()), retrieve())

# ==============================================================================

"""
    3. Dict 字典
"""

message = {
    "role": "user",
    "content": "Hello World!"
}


print(type(message))
print(message["role"])
print(message.get("score", 0))

message["model"] = "qwen"
message.setdefault("res", "hahaha!")
print(message)

print(message.keys())
print(message.values())
print(message.items(), type(message.items()))

"""
怎么取出 message.items() ？

1. for 循环
for key, value in message.items():

2. list(message.items())[0] 用list 包一层取 index

3. next(iter()), 如果只取第一个元素（字典很大时更省内存）
key, value = next(iter(message.items()))
print(key, value)
"""

# 字典合并
default_config = {
    "temperature": 0.7,
    "max_tokens": 2048
}

user_config = {
    "temperature": 0.2
}


# config = {
#     **default_config,
#     **user_config
# }

# 或者
config = default_config | user_config

print(config)


"""
    4. Set 集合
    
    集合具有去重、无序、成员查找通常较快的特点
"""

ids = [1, 2, 2, 3, 3]

unique_ids = set(ids)
print(unique_ids, type(unique_ids))


dense_ids = {1, 2, 3, 4}
sparse_ids = {3, 4, 5, 6}

print(dense_ids | sparse_ids)  # 并集
print(dense_ids & sparse_ids)  # 交集
print(dense_ids - sparse_ids)  # 差集



