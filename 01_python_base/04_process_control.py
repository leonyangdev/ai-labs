
# 1. 基础 if / elif / else
print("=== 基础 if / elif / else ===")
score = 87

if score >= 90:
    print("优秀")
elif score >= 60:
    print("及格")
else:
    print("不及格")

# 2. 真值判断（Truthiness）
# 空列表、空字典、空字符串、0、None 都会被当作 False
print("\n=== 真值判断 ===")
values = [0, "", [], {}, None, "hello", [1, 2]]
for v in values:
    if v:
        print(repr(v), "-> 真值")
    else:
        print(repr(v), "-> 假值")

# 3. 条件表达式（三元运算）：一行写完简单的 if-else
print("\n=== 条件表达式 ===")
age = 20
label = "成年" if age >= 18 else "未成年"
print(f"{age} 岁: {label}")

# 4. 逻辑运算符 and / or / not
print("\n=== 逻辑运算符 ===")
temperature = 0.9
max_tokens = 2048

# and 返回第一个假值，或最后一个真值（短路求值）
if temperature > 0 and max_tokens >= 1024:
    print("参数校验通过")

# or 常用于给变量设置默认值
user_name = None
display_name = user_name or "匿名用户"
print("display_name:", display_name)

# not 取反
is_debug = False
if not is_debug:
    print("当前为生产环境")

# 5. 链式比较：Python 独有，等价于 18 <= age and age < 60
print("\n=== 链式比较 ===")
if 18 <= age < 60:
    print(f"{age} 岁属于劳动年龄")

# 6. in / not in 成员判断
print("\n=== 成员判断 ===")
allowed_models = {"gpt-4o", "qwen-max", "deepseek-chat"}
model = "qwen-max"

if model in allowed_models:
    print(f"{model} 是允许的模型")
else:
    print(f"{model} 不在白名单中")

text = "Hello AI"
if "AI" not in text:
    print("没有找到关键词")
else:
    print("找到了关键词 AI")

# 7. match-case 结构化匹配（Python 3.10+）
print("\n=== match-case 匹配 ===")


def handle_command(command):
    match command:
        case "start":
            return "启动服务"
        case "stop":
            return "停止服务"
        case "restart":
            return "重启服务"
        case _:  # 兜底分支，类似 default
            return f"未知命令: {command}"


for cmd in ["start", "stop", "hello"]:
    print(f"{cmd}: {handle_command(cmd)}")

# match-case 也能匹配结构和类型
print("\n=== match-case 匹配结构 ===")


def describe(value):
    match value:
        case {"role": role, "content": _}:  # 字典里必须有这两个 key
            return f"一条消息，角色是 {role}"
        case [x, y]:  # 长度为 2 的列表
            return f"二元组: {x} 和 {y}"
        case int() | float() as num if num > 0:  # 类型 + 守卫条件
            return f"正数: {num}"
        case _:
            return "其他类型"


print(describe({"role": "user", "content": "你好"}))
print(describe([1, 2]))
print(describe(3.14))
print(describe("字符串"))

# 8. for 循环中的 break / continue / else
print("\n=== break / continue ===")
nums = [1, 2, 3, 4, 5]
for n in nums:
    if n == 3:
        continue  # 跳过本次循环，继续下一次
    print(n, end=" ")
print()

# break：找到目标就立刻退出循环
target = 4
for n in nums:
    if n == target:
        print(f"找到了 {target}")
        break

# for-else：循环正常结束（没被 break 打断）时执行 else
print("\n=== for-else ===")
for n in nums:
    if n == 100:
        print("找到了 100")
        break
else:
    print("循环完整跑完，没有找到 100")

# 9. while 循环 + break
print("\n=== while 循环 ===")
attempts = 0
max_attempts = 3
while attempts < max_attempts:
    attempts += 1
    print(f"第 {attempts} 次尝试")
    if attempts == 2:
        print("第二次就成功了，提前退出")
        break

# while 配合 continue 做过滤
print("\n=== while + continue ===")
i = 0
while i < 6:
    i += 1
    if i % 2 == 0:
        continue
    print(i, end=" ")
print()

# 10. 综合小例子：带重试的请求处理
print("\n=== 综合例子：带重试的请求处理 ===")


def fake_request(attempt):
    """模拟请求：前两次失败，第三次成功"""
    return attempt >= 3


def request_with_retry(max_retries=3):
    for attempt in range(1, max_retries + 1):
        if fake_request(attempt):
            return f"第 {attempt} 次请求成功"
        print(f"第 {attempt} 次请求失败，准备重试")
    return "重试次数用尽，请求失败"


print(request_with_retry())
