# ==============================================================================
# 同步串行 vs 异步并发
# 核心思想：单线程 + 事件循环，在等 IO 的间隙切去干别的活。
#           并发（concurrency）≠ 并行（parallelism）：异步靠"切换"，不靠"多核"。
# ==============================================================================

import asyncio
import time

print("=== 同步 vs 异步 ===")

# 场景：3 个各需 0.3 秒的"网络请求"
#   同步写法：一个等完再发下一个，总耗时 ≈ 0.9 秒
#   异步写法：三个同时发出去，总耗时 ≈ 0.3 秒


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