# ==============================================================================
# 第 5 课：线程池 ThreadPoolExecutor
#
# 为什么不直接到处 Thread(...)：
#   · 每个线程都有创建/销毁开销（栈、内核对象）
#   · 线程数失控会把内存和调度压垮（1 万个线程基本等于自杀）
#   · 自己管理 join、结果收集、异常很啰嗦
#
# 线程池 = 预先创建固定数量的线程，任务排队交给它们执行，复用线程。
# 用法只要记两种提交方式：
#   executor.map(func, 可迭代对象)      → 按输入顺序返回结果（简单）
#   executor.submit(func, *args)         → 得到 Future，可 as_completed 处理
# ==============================================================================

import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def fetch(url: str, delay: float) -> str:
    """模拟一次网络请求：耗时不同，返回结果"""
    time.sleep(delay)
    return f"{url} ({delay}s)"


def main() -> None:
    # --------------------------------------------------------------------------
    # 1. map：最简单，结果顺序和输入一致
    # --------------------------------------------------------------------------
    print("=== 1. map ===")
    urls = ["a.com", "b.com", "c.com", "d.com"]
    delays = [0.3, 0.1, 0.2, 0.1]

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        # 注意：参数要用 zip 拆成两个可迭代对象传进去
        results = list(pool.map(fetch, urls, delays))
    cost = time.perf_counter() - start

    for r in results:
        print(f"  {r}")
    print(f"  总耗时 {cost:.2f}s（4 个请求并发，≈ 最慢的 0.3s，而不是 0.7s）")
    print("  map 的特点：结果顺序 = 输入顺序，即使 b.com 先完成也排在第 2 位")

    # --------------------------------------------------------------------------
    # 2. submit + as_completed：谁先完成先处理谁
    # --------------------------------------------------------------------------
    print("\n=== 2. submit + as_completed ===")
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {
            pool.submit(fetch, url, delay): url
            for url, delay in zip(urls, delays)
        }
        for fut in as_completed(futures):  # 按"完成先后"产出，不按提交顺序
            url = futures[fut]
            print(f"  先完成的是 {url} -> {fut.result()}")

    # 适合"结果一到就先处理"的场景：边抓边写库、边下边解析

    # --------------------------------------------------------------------------
    # 3. 异常：Future 会把子线程里的异常保存下来，result() 时重新抛出
    # --------------------------------------------------------------------------
    print("\n=== 3. 异常处理 ===")

    def may_fail(x: int) -> int:
        if x == 2:
            raise ValueError(f"x={x} 不合法")
        return x * 10

    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(may_fail, i) for i in range(4)]
        for f in futures:
            try:
                print(f"  结果: {f.result()}")
            except ValueError as e:
                print(f"  捕获到子线程异常: {e}")

    # --------------------------------------------------------------------------
    # 4. max_workers 怎么定
    # --------------------------------------------------------------------------
    print("\n=== 4. 线程数怎么定 ===")
    print("  IO 密集（HTTP/DB/文件）: 可以远大于 CPU 核数，常见 10~100，看对端限流")
    print("  CPU 密集               : 设成 CPU 核数也没用，GIL 会让它们排队（用进程池）")
    print("  默认值（3.8+）         : min(32, CPU 核数 + 4)，够用就别乱调")

    # 用 with 语句时，退出会自动 shutdown(wait=True)：等所有任务跑完再继续
    # 不写 with 就必须手动 pool.shutdown()，否则线程可能一直挂着


if __name__ == "__main__":
    main()


# ==============================================================================
# 线程池 vs 手动 Thread：
#   任务数量固定且要精细控制每个线程  → Thread
#   任务是一批同构的活（一批 URL、一批文件）→ 线程池，代码短得多
#
# 结果收集口诀：
#   要保序   → map
#   要最快   → as_completed
#   要单个跟踪 → submit 得到 Future，用 done() / result(timeout=...)
# ==============================================================================