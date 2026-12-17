# ==============================================================================
# 异步并发控制：Semaphore 限流、async for、TaskGroup、并发编排
# ==============================================================================

import asyncio
import time

# ------------------------------------------------------------------------------
# 1. 并发限流：Semaphore
# ------------------------------------------------------------------------------
# gather 会一次性全发出去。如果任务是打外部 API，可能被限流，
# 用 Semaphore 控制"最多同时几个"。
print("=== 1. Semaphore 限流 ===")


async def limited_task(i: int, sem: asyncio.Semaphore, active: dict):
    async with sem:  # 最多允许 N 个协程同时进入
        active["n"] += 1
        print(f"  任务 {i} 进入，当前同时运行 {active['n']} 个")
        await asyncio.sleep(0.1)
        active["n"] -= 1
        return i


async def semaphore_demo():
    sem = asyncio.Semaphore(2)  # 最多同时 2 个
    active = {"n": 0}
    start = time.perf_counter()
    results = await asyncio.gather(*(limited_task(i, sem, active) for i in range(6)))
    print(f"  全部完成: {sorted(results)}，耗时 {time.perf_counter() - start:.2f}s")
    print("  6 个任务、并发上限 2、每个 0.1s → 0.3s（若不限流只需 0.1s）")


asyncio.run(semaphore_demo())


# ------------------------------------------------------------------------------
# 2. 异步迭代：async for / 异步生成器
# ------------------------------------------------------------------------------
# 普通生成器用 yield，异步生成器用 yield + async def，
# 消费时要用 async for。
print("\n=== 2. 异步迭代 ===")


async def async_countdown(n: int):
    """异步生成器：每产出一次之间可以 await（比如从网络一页页拉数据）"""
    for i in range(n, 0, -1):
        await asyncio.sleep(0.02)
        yield i


async def async_for_demo():
    items = []
    async for value in async_countdown(3):
        items.append(value)
        print(f"  收到: {value}")
    print(f"  全部收到: {items}")


asyncio.run(async_for_demo())


# ------------------------------------------------------------------------------
# 3. TaskGroup（Python 3.11+）：更现代的并发写法
# ------------------------------------------------------------------------------
# 相比 gather，TaskGroup 有结构化并发保证：退出 with 块时，所有任务一定结束，
# 且任一任务失败会取消其余任务，异常以 ExceptionGroup 形式抛出。
print("\n=== 3. TaskGroup ===")


async def may_fail(name: str, fail: bool):
    await asyncio.sleep(0.05)
    if fail:
        raise RuntimeError(f"{name} 出错了")
    return f"{name} 成功"


async def taskgroup_demo():
    async with asyncio.TaskGroup() as tg:
        t1 = tg.create_task(may_fail("X", False))
        t2 = tg.create_task(may_fail("Y", False))
    # 出了 with 块，两个任务都已经完成
    print(f"  结果: {t1.result()}, {t2.result()}")

    # 一个失败，其余被取消，最终抛 ExceptionGroup
    try:
        async with asyncio.TaskGroup() as tg:
            tg.create_task(may_fail("P", False))
            tg.create_task(may_fail("Q", True))
    except* RuntimeError as eg:
        print(f"  ExceptionGroup 捕获: {[str(e) for e in eg.exceptions]}")


asyncio.run(taskgroup_demo())


# ------------------------------------------------------------------------------
# 4. 实战：并发抓取多个"页面"
# ------------------------------------------------------------------------------
print("\n=== 4. 实战：并发任务编排 ===")


async def fetch_page(url: str, delay: float) -> dict:
    await asyncio.sleep(delay)
    return {"url": url, "size": len(url) * 10}


async def crawl():
    urls = [("site-a.com", 0.3), ("site-b.com", 0.1), ("site-c.com", 0.2)]

    start = time.perf_counter()
    pages = await asyncio.gather(*(fetch_page(u, d) for u, d in urls))
    cost = time.perf_counter() - start

    for p in pages:
        print(f"  {p['url']}: {p['size']} 字节")
    print(f"  总耗时 {cost:.2f}s（最长单个耗时 0.3s，说明是并发）")


asyncio.run(crawl())


# ------------------------------------------------------------------------------
# 小结
# ------------------------------------------------------------------------------
# 1. async def 定义协程函数，调用它得到协程对象，必须 await / create_task 才会执行
# 2. await 的作用是"让出控制权给事件循环"，这是并发的来源
# 3. 入口用 asyncio.run() 启动事件循环
# 4. 并发执行：gather（简单）、create_task（后台）、TaskGroup（结构化，推荐新版）
# 5. async 里不能有阻塞调用（time.sleep / 同步 requests），要用 await 版或 to_thread
# 6. 异步适合 IO 密集（网络、文件、数据库），CPU 密集应该用多进程