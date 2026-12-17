# ==============================================================================
# 综合示例：参数校验 + 失败重试 + 自定义异常 + 异常链
# 把前三个文件的技巧串起来：捕获预期的异常、记录、用 from 保留原因
# ==============================================================================

print("=== 综合示例：失败重试 ===")


class AppError(Exception):
    """业务异常基类（与 02_raise_and_custom.py 相同，保证本文件可独立运行）"""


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