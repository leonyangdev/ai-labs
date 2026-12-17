# ==============================================================================
# 第 6 课：多进程 multiprocessing（独立内存 + 独立 GIL）
#
# 和线程最大的三个差别：
#   ① 每个进程有独立内存：子进程改全局变量，主进程看不到
#   ② 每个进程有独立解释器和独立 GIL：CPU 密集能真正并行
#   ③ 启动开销大：要把解释器再拉起一份，函数和参数还要序列化（pickle）
#
# 因此进程有两个"必须遵守"的规矩（macOS/Windows 的 spawn 模式下尤其严格）：
#   · 要执行的函数必须定义在模块顶层，不能是嵌套函数或 lambda（无法 pickle）
#   · 启动代码必须写在 if __name__ == "__main__": 里面，否则会无限递归地叉进程
# ==============================================================================

import multiprocessing
import os
import time
from multiprocessing import Pipe, Process, Queue, Value

# 演示"子进程改全局变量无效"用的全局变量
global_counter = 0


# ------------------------------------------------------------------------------
# 以下函数都会被"丢进子进程"执行，所以必须是模块顶层函数
# ------------------------------------------------------------------------------
def who_am_i(name: str) -> None:
    print(
        f"  [{name}] pid={os.getpid()} ppid={os.getppid()} "
        f"进程名={multiprocessing.current_process().name}",
        flush=True,
    )


def bump_global() -> None:
    global global_counter
    global_counter += 1
    print(f"  [子进程] 自己那份 global_counter = {global_counter}", flush=True)


def put_to_queue(q: Queue, msg: str) -> None:
    q.put(msg)  # 通过队列把数据送回主进程


def pipe_worker(conn) -> None:
    msg = conn.recv()
    conn.send(f"我收到了 {msg!r}")
    conn.close()


def add_in_shared(counter, times: int) -> None:
    # Value 是"共享内存中的一块"，必须加锁才能安全累加
    for _ in range(times):
        with counter.get_lock():
            counter.value += 1


def f(x: int) -> int:
    return x * x


def main() -> None:
    # --------------------------------------------------------------------------
    # 1. 基本用法：Process(target=顶层函数, args=...)
    # --------------------------------------------------------------------------
    print("=== 1. 启动进程 ===")
    print(f"  主进程 pid={os.getpid()}")
    p1 = Process(target=who_am_i, args=("P1",), name="child-1")
    p2 = Process(target=who_am_i, args=("P2",), name="child-2")

    start = time.perf_counter()
    for p in (p1, p2):
        p.start()          # 真正 fork/spawn 出一个新进程
    for p in (p1, p2):
        p.join()           # 等子进程结束
    print(f"  两个进程各干 0 秒活儿，启动+回收共 {time.perf_counter() - start:.2f}s（这就是进程的开销）")
    print(f"  子进程退出码: {p1.exitcode}, {p2.exitcode}（0 = 正常结束）")

    # --------------------------------------------------------------------------
    # 2. 内存隔离：子进程改不动主进程的变量
    # --------------------------------------------------------------------------
    print("\n=== 2. 内存隔离 ===")
    global global_counter
    global_counter = 0
    p = Process(target=bump_global)
    p.start()
    p.join()
    print(f"  子进程加完 1 次后，主进程看到的 global_counter = {global_counter}")

    # --------------------------------------------------------------------------
    # 3. 进程之间怎么传数据：Queue（最常用）
    # --------------------------------------------------------------------------
    print("\n=== 3. Queue 传数据 ===")
    q: Queue = Queue()
    p = Process(target=put_to_queue, args=(q, "来自子进程的问候"))
    p.start()
    p.join()
    print(f"  主进程从队列取到: {q.get()!r}")

    # --------------------------------------------------------------------------
    # 4. Pipe：双向通道，适合两个进程一对一通信
    # --------------------------------------------------------------------------
    print("\n=== 4. Pipe 双向通信 ===")
    parent_conn, child_conn = Pipe()
    p = Process(target=pipe_worker, args=(child_conn,))
    p.start()
    parent_conn.send("你好，子进程")
    print(f"  主进程收到回包: {parent_conn.recv()!r}")
    p.join()

    # --------------------------------------------------------------------------
    # 5. 共享状态：Value（共享内存）+ 锁
    # --------------------------------------------------------------------------
    print("\n=== 5. Value 共享计数 ===")
    # "i" 表示 C 语言 int；没有它就只能靠 Queue 传结果
    counter = Value("i", 0)
    ps = [Process(target=add_in_shared, args=(counter, 1000)) for _ in range(4)]
    for p in ps:
        p.start()
    for p in ps:
        p.join()
    print(f"  4 个进程各加 1000 次，结果 = {counter.value}（共享内存 + 锁，正确）")
    print("  注意：Value 只适合简单共享；复杂对象用 Manager 或队列，别硬塞")

    # --------------------------------------------------------------------------
    # 6. 进程池（下一课细讲）：一次创建多个进程复用
    # --------------------------------------------------------------------------
    print("\n=== 6. 进程池 ===")
    with multiprocessing.Pool(processes=2) as pool:
        results = pool.map(f, [1, 2, 3, 4])
    print(f"  pool.map 结果: {results}")

    # --------------------------------------------------------------------------
    # 7. 平台差异：spawn / fork
    # --------------------------------------------------------------------------
    print("\n=== 7. 启动方式 ===")
    print(f"  当前平台默认: {multiprocessing.get_start_method()}")
    print("  fork   : Linux 默认，复制父进程内存，快；但多线程程序里用 fork 有风险")
    print("  spawn  : macOS/Windows 默认，重新启动解释器再 import 主模块，慢但干净")
    print("  → 这就是为什么必须写 if __name__ == '__main__' 且 target 函数放顶层")


if __name__ == "__main__":
    main()


# ==============================================================================
# 多进程使用清单（踩过的坑都在这里）
#   ① target 必须是模块顶层函数；lambda / 嵌套函数 / 不可 pickle 对象都会报错
#   ② 启动代码必须放在 if __name__ == "__main__": 下（spawn 会重新 import 本模块）
#   ③ 全局变量、类属性都不共享；要共享用 Queue / Pipe / Value / Manager
#   ④ 子进程的 print 可能被缓冲，调试时加 flush=True
#   ⑤ 子进程的异常不会自动冒到主进程，检查 p.exitcode，或用进程池收集 Future
#   ⑥ 进程不是越多越好：进程数 ≈ CPU 核数，超了只会增加切换和内存开销
# ==============================================================================