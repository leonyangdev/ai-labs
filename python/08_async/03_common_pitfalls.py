# ==============================================================================
# 异步常见坑：阻塞调用毁掉并发、gather 的异常、超时控制
# ==============================================================================

import asyncio
import time

# ------------------------------------------------------------------------------
# 1. time.sleep vs asyncio.sleep —— 最容易踩的坑
# ------------------------------------------------------------------------------
# 在 async 函数里直接写 time.sleep()：整个事件循环被卡死，期间任何协程都无法调度，
# 并发直接退化成串行。对比下面三种写法：
print("=== 1. 阻塞调用会毁掉并发 ===")


async def blocking_fetch(n: int):
    """❌ 错误示范：在协程里调用阻塞函数"""
    time.sleep(0.2)  # 这 0.2 秒里事件循环完全停摆
    return n


async def async_fetch(n: int):
    """✅ 正确示范：用 await 让出控制权"""
    await asyncio.sleep(0.2)  # 这 0.2 秒里事件循环可以去跑别的协程
    return n


async def blocking_vs_async():
    # ---- ❌ 阻塞写法：gather 也没用，还是串行 ----
    start = time.perf_counter()
    await asyncio.gather(*(blocking_fetch(i) for i in range(3)))
    print(f"  ❌ time.sleep  + gather: {time.perf_counter() - start:.2f}s（串行）")

    # ---- ✅ 异步写法：真正并发 ----
    start = time.perf_counter()
    await asyncio.gather(*(async_fetch(i) for i in range(3)))
    print(f"  ✅ await sleep + gather: {time.perf_counter() - start:.2f}s（并发）")

    # ---- ✅ 已有阻塞函数改不动时：丢到线程池 ----
    # asyncio.to_thread 会把 time.sleep 交给线程执行，事件循环不被卡住
    start = time.perf_counter()
    await asyncio.gather(*(asyncio.to_thread(time.sleep, 0.2) for _ in range(3)))
    print(f"  ✅ to_thread 包装:      {time.perf_counter() - start:.2f}s（并发）")


asyncio.run(blocking_vs_async())


# ------------------------------------------------------------------------------
# 2. 异常处理：gather 的默认行为 vs return_exceptions
# ------------------------------------------------------------------------------
print("\n=== 2. 并发任务的异常 ===")


async def may_fail(name: str, fail: bool):
    await asyncio.sleep(0.05)
    if fail:
        raise RuntimeError(f"{name} 出错了")
    return f"{name} 成功"


async def exception_demo():
    # 默认：任意一个任务抛异常，gather 立即向上抛，其他任务的结果丢失
    try:
        await asyncio.gather(may_fail("A", False), may_fail("B", True))
    except RuntimeError as e:
        print(f"  默认模式捕获到: {e}")

    # return_exceptions=True：异常当成结果返回，不会中断其他任务
    results = await asyncio.gather(
        may_fail("C", False),
        may_fail("D", True),
        may_fail("E", False),
        return_exceptions=True,
    )
    for r in results:
        if isinstance(r, Exception):
            print(f"  异常结果: {type(r).__name__}: {r}")
        else:
            print(f"  正常结果: {r}")


asyncio.run(exception_demo())


# ------------------------------------------------------------------------------
# 3. 超时控制：wait_for / asyncio.timeout
# ------------------------------------------------------------------------------
print("\n=== 3. 超时控制 ===")


async def slow_operation():
    await asyncio.sleep(1.0)
    return "终于好了"


async def timeout_demo():
    try:
        # 超过 0.2 秒还没完成，就放弃并抛 TimeoutError
        result = await asyncio.wait_for(slow_operation(), timeout=0.2)
        print(f"  结果: {result}")
    except TimeoutError:
        print("  超时了，放弃等待")

    # Python 3.11+ 也可以写成 async with asyncio.timeout(0.2)
    try:
        async with asyncio.timeout(0.2):
            await slow_operation()
    except TimeoutError:
        print("  asyncio.timeout 同样生效")


asyncio.run(timeout_demo())