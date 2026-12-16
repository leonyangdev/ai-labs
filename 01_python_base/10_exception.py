
# ==============================================================================
# Python 异常处理（Exception）
# 核心思想：异常是"正常流程之外"的情况，用 try/except 分离错误处理与业务逻辑；
#          捕获后要么处理、要么带上上下文继续抛，绝不静默吞掉。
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
    print(f"str(e): {e}")            # 只显示第一个参数
    print(f"e.args: {e.args}")       # 所有构造参数组成的元组
    print(f"是 Exception 吗: {isinstance(e, Exception)}")


# ------------------------------------------------------------------------------
# 6. 主动抛出 raise，以及异常链 raise ... from ...
# ------------------------------------------------------------------------------
print("\n=== 6. raise 与异常链 ===")


def set_age(age):
    if not isinstance(age, int):
        # 主动抛出：告诉调用方"你传错了"
        raise TypeError(f"age 必须是 int，实际是 {type(age).__name__}")
    if age < 0:
        raise ValueError(f"age 不能为负数: {age}")
    return age


try:
    set_age(-1)
except ValueError as e:
    print(f"捕获: {e}")


def load_config(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError as e:
        # raise ... from ...：保留原始异常，形成异常链，
        # traceback 里会显示 "The above exception was the direct cause of..."
        raise RuntimeError(f"配置文件加载失败: {path}") from e


try:
    load_config("missing.json")
except RuntimeError as e:
    print(f"捕获: {e}")
    print(f"原始异常: {type(e.__cause__).__name__}")


# ------------------------------------------------------------------------------
# 7. 自定义异常
# ------------------------------------------------------------------------------
# 约定：业务异常继承 Exception（不要继承 BaseException，那是给系统退出用的）
print("\n=== 7. 自定义异常 ===")


class AppError(Exception):
    """所有业务异常的基类，便于上层统一捕获"""


class ValidationError(AppError):
    """参数校验失败"""

    def __init__(self, field, message):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


def create_user(name):
    if not name.strip():
        raise ValidationError("name", "不能为空")
    return {"name": name}


try:
    create_user("  ")
except ValidationError as e:
    # 既能用统一基类捕获，也能拿到结构化字段
    print(f"校验失败 -> 字段={e.field}, 原因={e.message}")


# ------------------------------------------------------------------------------
# 8. 反模式与最佳实践
# ------------------------------------------------------------------------------
print("\n=== 8. 反模式 ===")

# ❌ 反模式 1：裸 except 会连 KeyboardInterrupt、SystemExit 一起吞掉
# try:
#     ...
# except:
#     pass

# ❌ 反模式 2：except Exception: pass 静默吞异常，出问题无从排查
# try:
#     ...
# except Exception:
#     pass

# ✅ 正确做法：只捕获预期内的异常；要兜底就记录日志再决定是否继续抛
def safe_parse(text):
    try:
        return int(text)
    except ValueError as e:
        print(f"  [WARN] 跳过非法输入 {text!r}: {e}")  # 记录而不是静默
        return None


safe_parse("abc")


# ✅ 继续抛（re-raise）的两种写法 --------------------------------------------

# 写法一：裸 raise —— 记录后原样重新抛出当前异常
#   优点：traceback 完整保留，能看到最初出错的位置
#   注意：不要写 raise e，那样会改变 traceback 的起点
def parse_strict(text):
    try:
        return int(text)
    except ValueError as e:
        print(f"  [ERROR] 解析 {text!r} 失败，记录后继续向上抛")
        raise  # 只写 raise，等价于"重新抛出刚刚捕获的那个异常"


try:
    parse_strict("abc")
except ValueError as e:
    print(f"  外层捕获到: {type(e).__name__}: {e}")


# 写法二：包装成更贴切的业务异常后再抛，用 from 保留原始原因
#   适用：底层异常（如 ValueError）对调用方语义不清，想换成 AppError
def parse_or_raise(text):
    try:
        return int(text)
    except ValueError as e:
        raise AppError(f"输入 {text!r} 不是合法数字") from e


try:
    parse_or_raise("abc")
except AppError as e:
    print(f"  外层捕获到: {e}，原因: {type(e.__cause__).__name__}")


# 三种收尾方式对比：
#   处理掉        → 记录 + 返回兜底值（safe_parse）
#   原样继续抛    → 记录 + 裸 raise（parse_strict）
#   转换后继续抛  → raise NewError(...) from e（parse_or_raise）


# ------------------------------------------------------------------------------
# 9. 打印完整 traceback：traceback 模块
# ------------------------------------------------------------------------------
print("\n=== 9. traceback ===")
import traceback


def level_three():
    raise ValueError("最深处出错")


def level_two():
    level_three()


def level_one():
    try:
        level_two()
    except ValueError:
        print("只打印错误信息:")
        print(f"  {traceback.format_exc().strip().splitlines()[-1]}")
        print("完整调用栈（模拟日志记录）:")
        for line in traceback.format_exc().strip().splitlines()[-4:]:
            print(f"  {line}")


level_one()


# ------------------------------------------------------------------------------
# 10. 综合示例：参数校验 + 失败重试
# ------------------------------------------------------------------------------
print("\n=== 10. 综合示例 ===")


class RetryExhaustedError(AppError):
    """重试次数用尽"""


def unstable_task(attempt):
    """模拟：前两次失败，第三次成功"""
    if attempt < 3:
        raise ConnectionError(f"第 {attempt} 次连接失败")
    return "任务成功"


def run_with_retry(fn, max_retries=3):
    last_error = None
    for attempt in range(1, max_retries + 1):
        try:
            return fn(attempt)
        except ConnectionError as e:
            print(f"  第 {attempt} 次失败: {e}")
            last_error = e
    # 所有尝试都失败：抛出自定义异常，并用 from 保留最后一次的原始异常
    raise RetryExhaustedError(f"重试 {max_retries} 次仍失败") from last_error


print(run_with_retry(unstable_task))

# 演示重试耗尽的情况
try:
    run_with_retry(unstable_task, max_retries=2)
except RetryExhaustedError as e:
    print(f"捕获: {e}，原始异常: {type(e.__cause__).__name__}")
