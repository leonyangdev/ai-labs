# ==============================================================================
# dict 字典：键值映射
# 常见于配置、JSON、接口返回等场景
# ==============================================================================

message = {
    "role": "user",
    "content": "Hello World!",
}

print(type(message))
print(message["role"])          # 键不存在会抛 KeyError
print(message.get("score", 0))  # 键不存在时返回默认值，更安全

message["model"] = "qwen"               # 新增/覆盖
message.setdefault("res", "hahaha!")    # 键不存在才插入
print(message)

print(message.keys())
print(message.values())
print(message.items(), type(message.items()))


# ------------------------------------------------------------------------------
# 怎么取出 message.items()？
#   1. for 循环：for key, value in message.items():
#   2. list(message.items())[0]  用 list 包一层取 index
#   3. next(iter(message.items()))  只取第一个元素（字典很大时更省内存）
# ------------------------------------------------------------------------------
for key, value in message.items():
    print(f"{key} -> {value}")

first_key, first_value = next(iter(message.items()))
print(first_key, first_value)


# ------------------------------------------------------------------------------
# 字典合并：{**a, **b} 或 a | b（Python 3.9+）
# 后者的键会覆盖前者
# ------------------------------------------------------------------------------
default_config = {
    "temperature": 0.7,
    "max_tokens": 2048,
}

user_config = {
    "temperature": 0.2,
}

# config = {
#     **default_config,
#     **user_config
# }

# 或者
config = default_config | user_config

print(config)