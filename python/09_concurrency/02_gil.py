# ==============================================================================
# 第 2 课：GIL 到底是什么，它到底限制了谁
#
# GIL = Global Interpreter Lock，CPython 解释器的一把全局锁。
# 规则只有一条：同一时刻，一个进程里只有一个线程能执行 Python 字节码。
#
# 于是：
#   · 线程 A 拿到 GIL 才跑，跑一会儿主动/被动释放，线程 B 才能接着跑
#   · 这既不是"同时执行"，也不是"并行"，只是"快速轮流"
#
#   时间 →
#   线程A: ▓▓▓▓▓▓▓▓(持 GIL 执行)          [等 IO：主动释放 GIL]      ▓▓▓▓▓▓
#   线程B:                    ▓▓▓▓▓▓▓▓(拿到 GIL)                              ▓▓▓
#                              ↑ 每隔一小段时间（默认 5ms）也会强制换人
#
# 为什么要有 GIL：
#   ① CPython 用"引用计数"管理内存，多线程同时改计数会算错，加把大锁最省事
#   ② C 扩展（numpy 等）实现简单，不需要自己加锁
#   代价：多核 CPU 上跑纯 Python 计算，多线程用不上第二个核。
#
# 本课用两个实验把结论"打"出来，而不是只背结论。
# ==============================================================================

import multiprocessing
import threading
import time
from concurrent.futures import ProcessPoolExecutor

N = 20_000_000  # 每个 CPU 任务的循环次数（约 0.4 秒，太小看不出差别）


def cpu_task(n: int) -> int:
    """纯 Python 计算：CPU 密集"""
    total = 0
    for i in range(n):
        total += i * i
    return total


def io_task(seconds: float) -> str:
    """sleep 模拟网络/磁盘等待：IO 密集（等待期间会释放 GIL）"""
    time.sleep(seconds)
    return "ok"


def run_serial(func, args_list):
    return [func(*args) for args in args_list]


def run_threads(func, args_list):
    results = [None] * len(args_list)

    def wrapper(index, args):
        results[index] = func(*args)

    threads = [
        threading.Thread(target=wrapper, args=(i, args)) for i, args in enumerate(args_list)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return results


def run_processes(func, args_list):
    # 进程池：每个子进程有自己的解释器和自己的 GIL
    with ProcessPoolExecutor(max_workers=len(args_list)) as pool:
        return list(pool.map(func, [args[0] for args in args_list]))


def main() -> None:
    # --------------------------------------------------------------------------
    # 实验一：CPU 密集 —— 多线程不提速
    # --------------------------------------------------------------------------
    print("=== 实验一：CPU 密集（纯 Python 计算）===")
    print(f"  机器逻辑 CPU 核数: {multiprocessing.cpu_count()}")

    t0 = time.perf_counter()
    run_serial(cpu_task, [(N,), (N,)])
    serial = time.perf_counter() - t0

    t0 = time.perf_counter()
    run_threads(cpu_task, [(N,), (N,)])
    threaded = time.perf_counter() - t0

    t0 = time.perf_counter()
    run_processes(cpu_task, [(N,), (N,)])
    processed = time.perf_counter() - t0

    print(f"  串行两个任务 : {serial:.2f}s")
    print(f"  两个线程     : {threaded:.2f}s   ← 没变快，GIL 让两个线程轮流用一个核")
    print(f"  两个进程     : {processed:.2f}s   ← 接近减半，各自持有独立的 GIL")
    print("  结论：CPU 密集任务想用满多核，只能用多进程（或 numpy 这类释放 GIL 的 C 扩展）")

    # --------------------------------------------------------------------------
    # 实验二：IO 密集 —— 多线程非常有效
    # --------------------------------------------------------------------------
    print("\n=== 实验二：IO 密集（sleep 模拟网络等待）===")
    io_args = [(0.3,), (0.3,), (0.3,)]

    t0 = time.perf_counter()
    run_serial(io_task, io_args)
    io_serial = time.perf_counter() - t0

    t0 = time.perf_counter()
    run_threads(io_task, io_args)
    io_threaded = time.perf_counter() - t0

    print(f"  串行三个请求 : {io_serial:.2f}s")
    print(f"  三个线程     : {io_threaded:.2f}s   ← 接近 0.3s，等待期间 GIL 是释放的")
    print("  结论：线程在等 IO 时不持锁，别的线程可以趁机执行，这就是并发的收益")

    # --------------------------------------------------------------------------
    # 实验三：GIL 不等于"线程安全"
    # --------------------------------------------------------------------------
    print("\n=== 实验三：GIL 不是线程安全的保证 ===")
    counter = 0

    def add_many():
        nonlocal counter
        for _ in range(1000):
            old = counter      # ① 读
            time.sleep(0)      # ② 人为在这里让出 GIL（真实场景是操作系统切换线程）
            counter = old + 1  # ③ 写：把别人已经写进去的值覆盖掉

    ts = [threading.Thread(target=add_many) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  4 线程各加 1000 次，结果 = {counter}（期望 4000）")
    print("  → GIL 只保证'同一时刻一个线程在跑'，不保证'你的三步操作不被打断'")
    print("  → 共享可变状态照样要加锁，详见 04_thread_shared_state.py")


if __name__ == "__main__":
    main()


# ==============================================================================
# 结论速查（背这两条就够用）
#
#   CPU 密集（计算、解析、加密、图像处理）
#     → 多进程；线程数超过核数没有意义
#
#   IO 密集（HTTP、数据库、文件、sleep）
#     → 多线程或协程；线程数可以远大于核数
#
# 补充几个常被追问的点：
#   ① numpy / hashlib / 部分 C 库在执行时会主动释放 GIL，所以这类"CPU 任务"
#      用多线程也可能变快 —— 因为它们真正计算时不在 Python 字节码层面
#   ② Python 3.13 起提供 free-threaded（无 GIL）构建，但默认版本仍带 GIL；
#      日常写业务代码按"有 GIL"来设计最稳
#   ③ GIL 解决的是"解释器内部一致性"，不解决业务数据的竞态，
#      共享可变状态照样要加锁（04 课）
# ==============================================================================