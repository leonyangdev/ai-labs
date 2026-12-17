# ==============================================================================
# 异常最佳实践：反模式、re-raise 的三种收尾、traceback 打印
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 反模式
# ------------------------------------------------------------------------------
print("=== 1. 反模式 ===")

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


# ------------------------------------------------------------------------------
# 2. 继续抛（re-raise）的两种写法
# ------------------------------------------------------------------------------
print("\n=== 2. re-raise ===")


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
#   适用：底层异常（如 ValueError）对调用方语义不清，想换成业务异常
class AppError(Exception):
    """业务异常基类（与 02_raise_and_custom.py 相同）"""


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
# 3. 打印完整 traceback：traceback 模块
# ------------------------------------------------------------------------------
print("\n=== 3. traceback ===")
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