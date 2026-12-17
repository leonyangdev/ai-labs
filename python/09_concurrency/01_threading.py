# ==============================================================================
# 多线程：threading 基础
# Thread(target=fn, args=...) 创建；start() 启动；join() 等到结束
# 前提认知（GIL）：同一进程内多个线程不能同时执行 Python 字节码，
# 所以多线程只适合 IO 密集场景（网络、文件、数据库），
# 纯 CPU 计算想提速要用 multiprocessing 多进程（见 02_multiprocessing.py）
# ==============================================================================

import threading
import time


def demo_threading():
    print("=== threading 多线程 ===")

    def worker(name, seconds):
        print(f"  线程 {name} 开始: {time.strftime('%H:%M:%S')}")
        time.sleep(seconds)  # 模拟 IO 阻塞；sleep 期间会释放 GIL，别的线程能跑
        print(f"  线程 {name} 结束，耗时 {seconds}s")

    # 1. 串行：一个接一个，总耗时 = 1 + 2 + 1 = 4s
    start = time.perf_counter()
    worker("串行-1", 1)
    worker("串行-2", 2)
    worker("串行-3", 1)
    print(f"  串行总耗时: {time.perf_counter() - start:.2f}s")

    # 2. 并发：三个线程同时跑，总耗时 ≈ 最长的那个 2s
    start = time.perf_counter()
    threads = [
        threading.Thread(target=worker, args=(f"并发-{i}", d))
        for i, d in enumerate([1, 2, 1], 1)
    ]
    for t in threads:
        t.start()  # start() 只是"通知线程开始跑"，立刻返回，不会等它结束
    for t in threads:
        t.join()  # join() 阻塞当前（主）线程，直到这个子线程执行完
    print(f"  并发总耗时: {time.perf_counter() - start:.2f}s")

    # 3. 竞态条件：counter += 1 其实是"读 → 改 → 写"三步，不是原子操作
    #    这里用 Barrier 把三步之间的空隙强制放大，让每个线程都读到同一个旧值，
    #    真实代码里这个空隙由操作系统的线程切换造成，不一定每次都复现
    value = 0
    barrier = threading.Barrier(4)  # 4 个线程都到齐才一起往下走

    def race_add():
        nonlocal value
        for _ in range(1000):
            old = value      # 读
            barrier.wait()   # 四个人都读到旧值了，再一起写
            value = old + 1  # 写：互相覆盖，更新丢失

    ts = [threading.Thread(target=race_add) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  不加锁: 4 线程各加 1000 次，结果 = {value}（应为 4000，说明丢了更新）")

    # 4. 加锁：Lock 保证"读-改-写"这三步同一时刻只有一个线程能进
    locked_value = 0
    lock = threading.Lock()

    def safe_add():
        nonlocal locked_value
        for _ in range(1000):
            with lock:  # 进 with 拿锁，出 with 自动释放（异常也会释放）
                locked_value += 1

    ts = [threading.Thread(target=safe_add) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  加锁:   4 线程各加 1000 次，结果 = {locked_value}（正确）")

    # 5. 守护线程：主线程结束时自动跟着退出，不等它跑完
    t = threading.Thread(target=worker, args=("daemon", 5))
    t.daemon = True
    t.start()
    print(f"  daemon 线程还活着吗: {t.is_alive()}（主线程退出时会被强制结束）")


if __name__ == "__main__":
    demo_threading()