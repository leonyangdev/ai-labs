# ==============================================================================
# 第 3 课：threading 基本用法（怎么开、怎么等、怎么退）
#
# 四步走：
#   1. 定义要干的活：一个普通函数
#   2. threading.Thread(target=函数, args=(参数,)) 创建线程
#   3. t.start() 启动（立刻返回，不会等它跑完）
#   4. t.join()  等它结束（可选，但通常需要）
#
# 最容易混的一点：
#   start()  = 开一个新线程去跑
#   run()    = 就在当前线程里当普通函数调用（几乎没人直接用）
# ==============================================================================

import threading
import time


def worker(name: str, seconds: float, tag: str = "") -> None:
    print(f"  [{name}] 开始，tag={tag!r}，所在线程={threading.current_thread().name}")
    time.sleep(seconds)  # 模拟耗时操作
    print(f"  [{name}] 结束")


def main() -> None:
    # --------------------------------------------------------------------------
    # 1. 创建与启动：target + args / kwargs
    # --------------------------------------------------------------------------
    print("=== 1. 创建并启动一个线程 ===")
    t = threading.Thread(
        target=worker,                 # 要执行的函数
        args=("A", 0.2),               # 位置参数，必须是元组
        kwargs={"tag": "hello"},       # 关键字参数，必须是字典
        name="worker-A",               # 线程名，调试时很有用
    )
    t.start()   # 开新线程执行，立刻返回
    t.join()    # 等这个线程结束再往下走
    print("  主线程继续")

    # --------------------------------------------------------------------------
    # 2. start() 与 run() 的区别（新手最容易错）
    # --------------------------------------------------------------------------
    print("\n=== 2. start() vs run() ===")
    t2 = threading.Thread(target=worker, args=("用run", 0.05), name="sync-demo")
    t2.run()   # 没有新线程！就是在主线程里同步执行了一遍
    print("  ↑ run() 是同步调用，执行完才打印这行")

    t3 = threading.Thread(target=worker, args=("用start", 0.05), name="async-demo")
    t3.start()  # 真的开了新线程，主线程不会卡住
    print("  ↑ start() 之后立刻打印这行，子线程还在跑")
    t3.join()
    # 注意：同一个 Thread 对象 start() 只能调用一次，第二次会 RuntimeError

    # --------------------------------------------------------------------------
    # 3. 并发跑多个线程：总耗时由最慢的决定
    # --------------------------------------------------------------------------
    print("\n=== 3. 多个线程并发 ===")
    threads = [
        threading.Thread(target=worker, args=(f"T{i}", delay), name=f"T{i}")
        for i, delay in enumerate([0.3, 0.2, 0.1], 1)
    ]
    start = time.perf_counter()
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print(f"  三个线程总耗时 {time.perf_counter() - start:.2f}s（≈ 最长的 0.3s，不是 0.6s）")

    # 如果不 join 会怎样：主线程先跑完，但 Python 会等所有非 daemon 线程结束才退进程
    print("\n  join 的作用：让主线程等子线程，拿到「全都干完了」这个确定状态")
    print("  不 join：主线程继续往下走，你无法保证任务在下一步之前已完成")

    # --------------------------------------------------------------------------
    # 4. 线程状态：is_alive()
    # --------------------------------------------------------------------------
    print("\n=== 4. 线程状态 ===")
    t4 = threading.Thread(target=worker, args=("慢线程", 0.5), name="slow")
    print(f"  启动前 is_alive={t4.is_alive()}")
    t4.start()
    time.sleep(0.05)
    print(f"  运行中 is_alive={t4.is_alive()}")
    t4.join()
    print(f"  结束后 is_alive={t4.is_alive()}")

    # --------------------------------------------------------------------------
    # 5. daemon 线程：主线程一退出就被强杀
    #    daemon 线程的核心特性:主线程一结束,守护线程就被强制终止,不管它有没有跑完。
    # --------------------------------------------------------------------------
    print("\n=== 5. daemon 线程 ===")
    # 用来做"后台清理""心跳上报"这类不该阻止程序退出的任务
    bg = threading.Thread(target=worker, args=("后台线程", 0.3), name="bg", daemon=True)
    bg.start()
    print(f"  daemon={bg.daemon}，主线程不等它，程序可以随时退出")
    # 注：本例里主线程后面还有代码，所以它其实能跑完；没有 join 时不一定能保证

    # --------------------------------------------------------------------------
    # 6. 另一种写法：继承 Thread 重写 run（了解即可，实际更推荐 target 方式）
    # --------------------------------------------------------------------------
    print("\n=== 6. 继承 Thread ===")

    class MyThread(threading.Thread):
        def __init__(self, name: str, seconds: float) -> None:
            super().__init__(name=f"custom-{name}")
            self.seconds = seconds

        def run(self) -> None:  # 线程启动后自动调用 run()
            print(f"  [{self.name}] run() 被执行，sleep {self.seconds}s")
            time.sleep(self.seconds)

    mt = MyThread("X", 0.1)
    mt.start()
    mt.join()
    print("  完成")


if __name__ == "__main__":
    main()


# ==============================================================================
# 记住这四条：
#   ① 线程的执行顺序不确定，取决于操作系统调度，不要依赖 print 顺序
#   ② start() 之后线程就在"同时"跑了，需要结果就 join()
#   ③ 非 daemon 线程会阻止程序退出；daemon 线程不会
#   ④ 线程里抛的异常不会传播到主线程，只在子线程里打印堆栈
#      （要收集异常请看第 5 课的 Future）
# ==============================================================================