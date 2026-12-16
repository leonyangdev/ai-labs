# ==============================================================================
# Python 异步编程（asyncio）
# 核心思想：单线程 + 事件循环，在等 IO 的间隙切去干别的活。
#           并发（concurrency）≠ 并行（parallelism）：异步靠"切换"，不靠"多核"。
# ==============================================================================

import asyncio
import time


# ------------------------------------------------------------------------------
# 1. 先看区别：同步串行 vs 异步并发
# ------------------------------------------------------------------------------
# 场景：3 个各需 0.3 秒的"网络请求"
#   同步写法：一个等完再发下一个，总耗时 ≈ 0.9 秒
#   异步写法：三个同时发出去，总耗时 ≈ 0.3 秒
print("=== 1. 同步 vs 异步 ===")


def fetch_sync(name: str, delay: float) -> str:
    """模拟一次阻塞式网络请求（用 time.sleep 假装在等 IO）"""
    time.sleep(delay)  # ← 关键：time.sleep 会卡住整个线程，期间什么都不能做
    return f"{name} 完成"


async def fetch_async(name: str, delay: float) -> str:
    """模拟一次异步网络请求"""
    await asyncio.sleep(delay)  # ← 关键：await 会把控制权交回事件循环
    return f"{name} 完成"


async def compare():
    # ---- 同步方式：串行 ----
    start = time.perf_counter()
    sync_results = [fetch_sync(f"任务{i}", 0.3) for i in range(3)]
    sync_cost = time.perf_counter() - start
    print(f"同步串行 结果: {sync_results}")
    print(f"同步串行 耗时: {sync_cost:.2f}s")

    # ---- 异步方式：并发 ----
    start = time.perf_counter()
    # asyncio.gather 把多个协程同时交给事件循环，谁先好谁先返回
    async_results = await asyncio.gather(
        fetch_async("任务A", 0.3),
        fetch_async("任务B", 0.3),
        fetch_async("任务C", 0.3),
    )
    async_cost = time.perf_counter() - start
    print(f"异步并发 结果: {async_results}")
    print(f"异步并发 耗时: {async_cost:.2f}s")
    print(f"快了约 {sync_cost / async_cost:.1f} 倍")


asyncio.run(compare())


# ------------------------------------------------------------------------------
# 2. async def 定义的是"协程函数"，调用它不会执行
# ------------------------------------------------------------------------------
# 这是初学最大的坑：async def 的函数被调用后，返回的是一个"协程对象"，
# 必须 await 它（或交给事件循环）才真正开始执行。
print("\n=== 2. 协程对象 ===")


async def say_hello():
    print("  hello 开始")
    await asyncio.sleep(0.1)
    print("  hello 结束")
    return "done"


async def coroutine_demo():
    coro = say_hello()              # 只创建协程对象，函数体一行都没执行
    print(f"  调用后的类型: {type(coro).__name__}")
    print(f"  状态: {asyncio.iscoroutine(coro)}")

    result = await coro             # 真正执行在这里
    print(f"  返回值: {result}")


asyncio.run(coroutine_demo())


# ------------------------------------------------------------------------------
# 3. 忘记 await 会怎样
# ------------------------------------------------------------------------------
print("\n=== 3. 忘记 await 的警告 ===")


async def forgotten():
    coro = say_hello()  # 创建了但没 await，函数体不会执行
    print(f"  协程已创建: {asyncio.iscoroutine(coro)}")

    # 必须手动关闭，或者 await 它，否则 Python 会报 "coroutine was never awaited"
    coro.close()


asyncio.run(forgotten())


# ------------------------------------------------------------------------------
# 4. await 的本质：把控制权交回事件循环
# ------------------------------------------------------------------------------
# await 一个耗时操作时，当前协程会"挂起"，事件循环去跑别的任务，
# 等这个操作好了再回来继续。这就是异步能并发的根本原因。
print("\n=== 4. await 的切换过程 ===")


async def worker(name: str, rounds: int):
    for i in range(rounds):
        print(f"  [{name}] 第 {i + 1} 轮开始")
        await asyncio.sleep(0.05)   # 这里让出控制权，别的任务可以插进来
        print(f"  [{name}] 第 {i + 1} 轮结束")


async def interleave():
    # 两个任务交替执行，输出会交错 —— 证明它们是"并发"而非"串行"
    await asyncio.gather(worker("A", 2), worker("B", 2))


asyncio.run(interleave())


# ------------------------------------------------------------------------------
# 5. create_task：把协程丢到后台跑，不阻塞当前流程
# ------------------------------------------------------------------------------
# gather 会等所有任务完成；create_task 则是"提交后立刻往下走"
print("\n=== 5. create_task ===")


async def background_job(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    print(f"  [后台] {name} 完成")
    return name


async def task_demo():
    task = asyncio.create_task(background_job("清理缓存", 0.1))
    print("  任务已提交，我继续做别的事")
    print("  做点别的...")
    result = await task  # 需要结果时再 await 它
    print(f"  拿到结果: {result}")


asyncio.run(task_demo())


# ------------------------------------------------------------------------------
# 6. time.sleep vs asyncio.sleep —— 最容易踩的坑
# ------------------------------------------------------------------------------
# 在 async 函数里直接写 time.sleep()：整个事件循环被卡死，期间任何协程都无法调度，
# 并发直接退化成串行。对比下面三种写法：
print("\n=== 6. 阻塞调用会毁掉并发 ===")


async def blocking_fetch(n: int):
    """❌ 错误示范：在协程里调用阻塞函数"""
    time.sleep(0.2)          # 这 0.2 秒里事件循环完全停摆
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
# 7. 异常处理：gather 的默认行为 vs return_exceptions
# ------------------------------------------------------------------------------
print("\n=== 7. 并发任务的异常 ===")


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
# 8. 超时控制：wait_for
# ------------------------------------------------------------------------------
print("\n=== 8. 超时控制 ===")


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


# ------------------------------------------------------------------------------
# 9. 并发限流：Semaphore
# ------------------------------------------------------------------------------
# gather 会一次性全发出去。如果任务是打外部 API，可能被限流，
# 用 Semaphore 控制"最多同时几个"。
print("\n=== 9. Semaphore 限流 ===")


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
# 10. 异步迭代：async for / 异步生成器
# ------------------------------------------------------------------------------
# 普通生成器用 yield，异步生成器用 yield + async def，
# 消费时要用 async for。
print("\n=== 10. 异步迭代 ===")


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
# 11. TaskGroup（Python 3.11+）：更现代的并发写法
# ------------------------------------------------------------------------------
# 相比 gather，TaskGroup 有结构化并发保证：退出 with 块时，所有任务一定结束，
# 且任一任务失败会取消其余任务，异常以 ExceptionGroup 形式抛出。
print("\n=== 11. TaskGroup ===")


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
# 12. 实战：并发抓取多个"页面"
# ------------------------------------------------------------------------------
print("\n=== 12. 实战：并发任务编排 ===")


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