# ==============================================================================
# 装饰器：不修改原函数代码，给它增加额外功能
# 本质：接收函数、返回新函数的高阶函数
# ==============================================================================

import time
from functools import wraps


# ------------------------------------------------------------------------------
# 1. 基础装饰器：统计耗时
# ------------------------------------------------------------------------------
print("=== 1. 耗时统计装饰器 ===")


def timer(func):
    """统计函数执行耗时的装饰器"""

    @wraps(func)  # 保留原函数的 __name__、__doc__ 等信息
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} 执行耗时: {elapsed:.4f}s")
        return result

    return wrapper


@timer
def slow_add(a, b):
    """一个故意变慢的加法"""
    time.sleep(0.1)
    return a + b


print(slow_add(1, 2))
print(slow_add.__name__)  # slow_add（@wraps 保留了名字）


# ------------------------------------------------------------------------------
# 2. 带参数的装饰器：本质是"返回装饰器的函数"
# ------------------------------------------------------------------------------
print("\n=== 2. 带参数的装饰器 ===")


def retry(times=3):
    """失败后自动重试的装饰器"""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"第 {attempt} 次失败: {e}")
                    if attempt == times:
                        raise
            return None

        return wrapper

    return decorator


call_times = {"n": 0}


@retry(times=3)
def unstable_request():
    """前两次抛出异常，第三次成功"""
    call_times["n"] += 1
    if call_times["n"] < 3:
        raise RuntimeError("网络抖动")
    return "请求成功"


print(unstable_request())