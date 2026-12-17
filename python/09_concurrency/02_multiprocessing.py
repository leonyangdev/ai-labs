# ==============================================================================
# 多进程：multiprocessing
# 每个进程有独立的内存 + 独立的解释器（也就有独立的 GIL），
# 所以 CPU 密集任务能真正并行；代价是启动慢、进程间传数据要序列化
# ==============================================================================

import multiprocessing
import os
import threading
import time

shared = 0  # 给下面"进程间内存不共享"的演示用


# 注意：交给子进程执行的函数必须定义在模块顶层，否则无法 pickle 序列化
def _mp_greet(name):
    print(f"  进程 {name} 启动，pid={os.getpid()}")
    time.sleep(1)
    print(f"  进程 {name} 结束，pid={os.getpid()}")


def _mp_bump():
    global shared
    shared += 1  # 改的是子进程自己那份副本，主进程看不到


def _mp_double(q, value):
    q.put(value * 2)  # 结果通过队列传回主进程


def _cpu_task(n):
    """纯 Python 累加（不用 numpy），这样才能看出 GIL / 多核的真实差别"""
    total = 0
    for i in range(n):
        total += i * i
    return total


def demo_multiprocessing():
    print("=== multiprocessing 多进程 ===")
    print(f"  当前启动方式: {multiprocessing.get_start_method()}"
          "（Linux 默认 fork；macOS/Windows 默认 spawn）")

    # 1. 基本用法：Process + start / join，和 Thread 的接口几乎一样
    start = time.perf_counter()
    p1 = multiprocessing.Process(target=_mp_greet, args=("A",))
    p2 = multiprocessing.Process(target=_mp_greet, args=("B",))
    p1.start()
    p2.start()
    p1.join()
    p2.join()
    print(f"  两个进程各睡 1s，总耗时 {time.perf_counter() - start:.2f}s")

    # 2. 内存不共享：每个进程各有一份自己的变量
    global shared
    shared = 0
    p = multiprocessing.Process(target=_mp_bump)
    p.start()
    p.join()
    print(f"  子进程内部执行 shared += 1 后，主进程里 shared = {shared}（各改各的副本）")

    #    要交换数据得用 Queue / Pipe / Value / Manager
    q = multiprocessing.Queue()
    p = multiprocessing.Process(target=_mp_double, args=(q, 21))
    p.start()
    p.join()
    print(f"  用 Queue 把结果传回来: 21 * 2 = {q.get()}")

    # 3. CPU 密集：串行 vs 多线程 vs 多进程
    N = 12_000_000
    print(f"\n  同样两个纯 Python 计算任务（每个 {N:,} 次累加）：")

    start = time.perf_counter()
    _cpu_task(N)
    _cpu_task(N)
    serial = time.perf_counter() - start

    start = time.perf_counter()
    ts = [threading.Thread(target=_cpu_task, args=(N,)) for _ in range(2)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    threaded = time.perf_counter() - start

    from concurrent.futures import ProcessPoolExecutor

    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=2) as pool:
        list(pool.map(_cpu_task, [N, N]))
    processed = time.perf_counter() - start

    print(f"    串行:   {serial:.2f}s")
    print(f"    多线程: {threaded:.2f}s  ← 没加速：GIL 让两个线程轮流用一个解释器")
    print(f"    多进程: {processed:.2f}s  ← 真并行：两个进程各占一个核")

    # 4. 平台差异（很关键）
    print("  另外：spawn 模式下子进程会重新 import 主模块，所以进程代码必须写在")
    print("  if __name__ == '__main__': 里，target 函数也必须是模块顶层函数")
    print("  选型：IO 密集 → 线程 / 协程；CPU 密集 → 进程；任务太小别开进程，启动开销不划算")


if __name__ == "__main__":
    demo_multiprocessing()