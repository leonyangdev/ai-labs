# ==============================================================================
# 第 7 课：进程池 ProcessPoolExecutor —— 以及"什么时候别开进程"
#
# 接口和线程池一模一样（map / submit / as_completed），区别只有两点：
#   · 任务在子进程执行 → 能真正并行吃多核
#   · 函数和参数必须可 pickle，且函数要定义在模块顶层
# ==============================================================================

import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


def cpu_task(n: int) -> int:
    """CPU 密集：纯 Python 循环"""
    total = 0
    for i in range(n):
        total += i * i
    return total


def tiny_task(x: int) -> int:
    """极小的任务：用来演示「进程开销吃掉收益」"""
    return x * x


def divide(x: int) -> float:
    """会失败的任务：演示子进程异常如何传回主进程"""
    return 100 / x


def main() -> None:
    print(f"=== 0. CPU 核数 {multiprocessing.cpu_count()} ===")

    # --------------------------------------------------------------------------
    # 1. CPU 密集：串行 vs 线程池 vs 进程池
    # --------------------------------------------------------------------------
    print("\n=== 1. CPU 密集三方式对比 ===")
    N = 20_000_000

    t0 = time.perf_counter()
    [cpu_task(N) for _ in range(2)]
    serial = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(cpu_task, [N, N]))
    threaded = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(cpu_task, [N, N]))
    processed = time.perf_counter() - t0

    print(f"  串行  : {serial:.2f}s")
    print(f"  线程池: {threaded:.2f}s   ← 没加速（GIL）")
    print(f"  进程池: {processed:.2f}s   ← 真并行，接近一半")
    print("  → CPU 密集任务的正确答案：进程池（或 numpy 这类会释放 GIL 的库）")

    # --------------------------------------------------------------------------
    # 2. 任务太小：进程启动/序列化开销会吃掉全部收益
    # --------------------------------------------------------------------------
    print("\n=== 2. 小任务反而更慢 ===")
    data = list(range(20_000))

    t0 = time.perf_counter()
    [tiny_task(x) for x in data]
    serial_tiny = time.perf_counter() - t0

    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(tiny_task, data))
    pool_tiny = time.perf_counter() - t0

    print(f"  串行 2 万个小任务: {serial_tiny:.3f}s")
    print(f"  进程池 2 万个小任务: {pool_tiny:.3f}s")
    print("  原因：每个任务都要打包参数、过 IPC、再打包结果；任务本身几乎不耗时")
    print("  对策：要么留在单进程，要么用 chunksize 批量提交（见下一节）")

    # --------------------------------------------------------------------------
    # 3. chunksize：把任务成批交给子进程，摊薄通信成本
    # --------------------------------------------------------------------------
    print("\n=== 3. chunksize 批量提交 ===")
    t0 = time.perf_counter()
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(tiny_task, data, chunksize=2000))
    print(f"  chunksize=2000 后: {time.perf_counter() - t0:.3f}s（明显少于逐条提交）")

    # --------------------------------------------------------------------------
    # 4. 异常也会传回主进程
    # --------------------------------------------------------------------------
    print("\n=== 4. 子进程异常 ===")

    with ProcessPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(divide, i) for i in (5, 0)]
        for f in futures:
            try:
                print(f"  结果: {f.result()}")
            except ZeroDivisionError as e:
                print(f"  捕获到子进程异常: {type(e).__name__}: {e}")

    # 注意：divide 必须定义在模块顶层。定义在 main() 里的嵌套函数无法 pickle，
    #       spawn 模式下会直接报 AttributeError / PicklingError。


if __name__ == "__main__":
    main()


# ==============================================================================
# 线程池 vs 进程池 选型表
#
#   任务类型            推荐                线程/进程数
#   ------------------  ------------------  ---------------------
#   HTTP / 数据库请求   线程池 / 协程       远大于核数（看对端限流）
#   文件读写            线程池              适度（如 8~32）
#   纯 Python 计算      进程池              ≈ CPU 核数
#   numpy/pandas 计算   线程池（会释放GIL） ≈ CPU 核数
#   任务很小很多        单进程 + chunksize  别开进程
#
# 一句话：先判断"瓶颈在等待还是在计算"——等待用线程/协程，计算用进程。
# ==============================================================================