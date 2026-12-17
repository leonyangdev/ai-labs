# ==============================================================================
# 异常处理基础：常见异常、try/except、else/finally、异常对象
# 核心思想：异常是"正常流程之外"的情况，用 try/except 分离错误处理与业务逻辑
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 常见内置异常一览
# ------------------------------------------------------------------------------
print("=== 1. 常见内置异常 ===")
from typing import Any

bad_any: Any = "a"  # 用 Any 包一下，避免类型检查器提前报运算符错误

cases = [
    ("ZeroDivisionError", lambda: 1 / 0),
    ("KeyError", lambda: {"a": 1}["b"]),
    ("IndexError", lambda: [1, 2][5]),
    ("ValueError", lambda: int("abc")),
    ("TypeError", lambda: bad_any + 1),
    ("AttributeError", lambda: getattr(1, "foo")),
    ("FileNotFoundError", lambda: open("不存在的文件.txt")),
]

for name, fn in cases:
    try:
        fn()
    except Exception as e:
        # type(e).__name__ 给出异常类名，str(e) 给出错误描述
        print(f"{name:20s} -> {type(e).__name__}: {e}")


# ------------------------------------------------------------------------------
# 2. try / except 基础
# ------------------------------------------------------------------------------
print("\n=== 2. try/except 基础 ===")


def parse_age(text):
    try:
        return int(text)
    except ValueError:
        # 只捕获"值错误"，其他异常照常向上抛
        print(f"  {text!r} 不是合法数字，返回 None")
        return None


print(parse_age("18"))
print(parse_age("十八"))


# ------------------------------------------------------------------------------
# 3. 捕获多个异常：多个分支 vs 元组
# ------------------------------------------------------------------------------
print("\n=== 3. 捕获多个异常 ===")


def divide(a, b):
    try:
        return a / b
    except ZeroDivisionError:
        print("  不能除以 0")
    except (TypeError, ValueError) as e:
        # 元组写法：这几种异常共用同一段处理逻辑
        print(f"  参数类型有问题: {type(e).__name__}: {e}")
    return None


print(divide(10, 2))
print(divide(10, 0))
print(divide(10, "x"))


# ------------------------------------------------------------------------------
# 4. else 与 finally
# ------------------------------------------------------------------------------
# else   ：try 块没有异常时才执行（用于放"只有成功才做"的事）
# finally：无论是否异常都执行（用于释放资源）
print("\n=== 4. else 与 finally ===")


def read_number(text):
    try:
        value = int(text)
    except ValueError:
        print(f"  解析 {text!r} 失败")
    else:
        print(f"  解析成功，结果是 {value}，还要做后续处理")
        return value
    finally:
        print(f"  [finally] 处理 {text!r} 结束（一定会打印）")
    return None


read_number("42")
read_number("abc")


# ------------------------------------------------------------------------------
# 5. 异常对象本身：args / 类名 / 类型判断
# ------------------------------------------------------------------------------
print("\n=== 5. 异常对象信息 ===")

try:
    raise ValueError("字段 age 必须是整数", "age", 18)
except ValueError as e:
    print(f"类型: {type(e).__name__}")
    print(f"str(e): {e}")       # 只显示第一个参数
    print(f"e.args: {e.args}")  # 所有构造参数组成的元组
    print(f"是 Exception 吗: {isinstance(e, Exception)}")