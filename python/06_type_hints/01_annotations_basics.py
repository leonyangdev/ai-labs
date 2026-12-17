# ==============================================================================
# 类型注解基础：变量注解、函数注解、容器类型、联合类型
# 注意：类型注解只是给人和静态检查工具（mypy / pyright）看的元数据，
#       不会在运行时强制检查，传错类型依然能跑（只是检查器会告警）。
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 变量注解与函数注解的基本写法
# ------------------------------------------------------------------------------
print("=== 1. 基本注解写法 ===")

# 变量注解：变量名: 类型 = 值
name: str = "小明"
age: int = 20
height: float = 1.75
is_student: bool = True

print(f"{name}, {age}, {height}, {is_student}")


# 函数注解：参数: 类型，-> 返回值类型
def greet(person: str, times: int = 1) -> str:
    return f"你好，{person}！" * times


print(greet("小红", 2))


# ------------------------------------------------------------------------------
# 2. 类型注解不影响运行时（只是元数据）
# ------------------------------------------------------------------------------
print("\n=== 2. 注解不强制运行时检查 ===")


def add(a: int, b: int) -> int:
    return a + b


# 传字符串也能运行，Python 不会因为注解报错
print(add("a", "b"))  # 输出 ab，运行时完全正常（只是检查器会告警）

# 可以用 __annotations__ 看到注解信息，它以字典形式存着
print(f"add 的注解: {add.__annotations__}")


# ------------------------------------------------------------------------------
# 3. 容器类型：list / dict / tuple / set（Python 3.9+ 直接用小写内置类型）
# ------------------------------------------------------------------------------
print("\n=== 3. 容器类型注解 ===")

nums: list[int] = [1, 2, 3]
score_map: dict[str, int] = {"小明": 90, "小红": 85}
point: tuple[int, int] = (10, 20)      # 定长元组：每个位置的类型都写出来
many: tuple[int, ...] = (1, 2, 3, 4)   # 变长元组：... 表示任意多个 int
tags: set[str] = {"python", "ai"}

print(f"list[int]: {nums}")
print(f"dict[str,int]: {score_map}")
print(f"tuple[int,int]: {point}")
print(f"tuple[int,...]: {many}")
print(f"set[str]: {tags}")


# ------------------------------------------------------------------------------
# 4. 联合类型：Union / Optional / |（3.10+）
# ------------------------------------------------------------------------------
print("\n=== 4. 联合类型 ===")
from typing import Union, Optional


def to_string(value: Union[int, float, str]) -> str:
    """Union[X, Y] 表示可以是其中任意一种类型"""
    return str(value)


print(to_string(42), to_string(3.14), to_string("hi"))


def find_user(user_id: int) -> Optional[dict]:
    """Optional[X] 等价于 Union[X, None]，表示可能返回 None"""
    users = {1: {"name": "小明"}}
    return users.get(user_id)


print(f"id=1: {find_user(1)}")
print(f"id=999: {find_user(999)}")  # None


def parse(value: int | str) -> int:
    """Python 3.10+ 可以用 | 直接写联合类型，最简洁"""
    return int(value)


print(parse(7), parse("123"))