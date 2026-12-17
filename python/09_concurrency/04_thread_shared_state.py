# ==============================================================================
# 第 4 课：线程共享内存 → 竞态 → Lock / Queue
#
# 线程最爽也最坑的地方：共享内存。
#   爽：直接改同一个 list / dict / 对象，不用序列化
#   坑：两个线程同时改同一个变量，可能"互相覆盖"（竞态条件）
#
# 为什么 GIL 挡不住？
#   GIL 只保证"同一时刻只有一个线程在执行字节码"，它不保证"你的三步操作不被打断"。
#   例如 value += 1 实际是三步：
#       读 value → 计算 +1 → 写回 value
#
#   但注意一个反直觉的事实：直接写下面这种紧循环，往往跑不出错误（结果正好 4000）：
#       for _ in range(1000):
#           old = value
#           value = old + 1
#   原因有两层（本例第 2 节会实测验证）：
#     ① GIL 默认每 5ms 才请求换线程，1000 次循环几十微秒就跑完了，根本没轮到切换
#     ② CPython 3.12 只在 RESUME / CALL / JUMP_BACKWARD 这些位置检查是否该换线程，
#        而这段循环体里"读"和"写"之间没有任何函数调用，
#        循环回边（JUMP_BACKWARD）又发生在一次自增已经完成之后
#        → 危险窗口在字节码层面根本不存在
#   所以真实业务里出问题，几乎都是"读和写之间夹了一个函数调用"：
#       读配置 → 查数据库/发 HTTP/写日志 → 用旧值写回
#   第 2.1 节用 time.sleep(0) 把这种"让出"显式塞进去，竞态立刻出现。
# ==============================================================================

import queue
import threading
import time


def main() -> None:
    # --------------------------------------------------------------------------
    # 1. 共享内存本身没问题：append / dict 赋值这类"单步"操作是安全的
    # --------------------------------------------------------------------------
    print("=== 1. 共享内存 ===")
    shared: list[int] = []

    def append_item(i: int) -> None:
        shared.append(i)  # 只调用一次 C 层方法，不会中途被切成"半个 append"

    ts = [threading.Thread(target=append_item, args=(i,)) for i in range(5)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  5 个线程各 append 一次: {sorted(shared)}")

    # --------------------------------------------------------------------------
    # 2. 竞态：先看一个"跑不出问题"的版本（结果就是 4000，这不是 bug）
    # --------------------------------------------------------------------------
    print("\n=== 2. 竞态条件（紧循环版，通常会跑出 4000）===")
    value = 0

    def race_add() -> None:
        nonlocal value
        for _ in range(1000):
            old = value        # ① 读
            value = old + 1    # ② 写

    ts = [threading.Thread(target=race_add) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  4 线程各加 1000 次，结果 = {value}（期望 4000）")
    print("  ⚠ 看到 4000 不代表没竞态，只代表这次没被切在'读'和'写'之间：")
    print("    ① GIL 默认每 5ms 才请求换线程，1000 次循环几十微秒就跑完了")
    print("    ② 换线程只发生在函数调用 / 循环回边等位置，而这里读写之间没有调用")
    print("       → 危险窗口根本不存在，所以每次都算对")

    # --------------------------------------------------------------------------
    # 2.1 把"切换点"塞进读写之间，问题立刻暴露
    # --------------------------------------------------------------------------
    print("\n=== 2.1 读写之间插入一次让出（等价于真实的查库/发请求）===")
    value = 0

    def race_add_with_yield() -> None:
        nonlocal value
        for _ in range(1000):
            old = value
            time.sleep(0)      # 主动让出 GIL：读完之后去"等了一次 IO"
            value = old + 1    # 醒来时 old 早已过期，写回去就覆盖了别人的更新

    ts = [threading.Thread(target=race_add_with_yield) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  结果 = {value}（期望 4000，大部分更新被覆盖掉了）")
    print("  → 真实业务里 time.sleep(0) 的位置通常是一次数据库查询或 HTTP 调用")

    # --------------------------------------------------------------------------
    # 2.2 教科书式复现：Barrier 强制"4 个人先都读完，再一起写"
    # --------------------------------------------------------------------------
    #   不想依赖 sleep 的时机，就用 Barrier 做到必然复现：
    #       barrier = threading.Barrier(4)
    #       for _ in range(1000):
    #           old = value
    #           barrier.wait()   # 4 个线程都读到旧值后才一起往下走
    #           value = old + 1
    #   结果必然接近 1000：4 个线程拿着同一个 old 去写，写 4 次只算 1 次。

    # --------------------------------------------------------------------------
    # 3. Lock：把"读-改-写"包成一个不可分割的临界区
    # --------------------------------------------------------------------------
    print("\n=== 3. 用 Lock 修复 ===")
    safe_value = 0
    lock = threading.Lock()

    def safe_add() -> None:
        nonlocal safe_value
        for _ in range(1000):
            with lock:          # 进入 with 时拿锁，出 with 自动释放（异常也会释放）
                old = safe_value
                time.sleep(0)  # 持锁期间照样会让出 GIL，但别的线程被挡在锁外，进不来
                safe_value = old + 1

    ts = [threading.Thread(target=safe_add) for _ in range(4)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    print(f"  加锁后结果 = {safe_value}（正确）")
    print("  代价：临界区内的代码变成串行执行，锁越少、临界区越小越好")

    # --------------------------------------------------------------------------
    # 4. RLock：可重入锁，同一个线程可以重复获取
    # --------------------------------------------------------------------------
    print("\n=== 4. RLock 可重入 ===")
    rlock = threading.RLock()

    def outer() -> None:
        with rlock:
            print("  outer 拿到锁")
            inner()          # 调用同样需要这把锁的函数

    def inner() -> None:
        with rlock:          # 如果是普通 Lock，这里会死锁（自己等自己）
            print("  inner 又拿到同一把锁（RLock 允许同一线程重入）")

    t = threading.Thread(target=outer)
    t.start()
    t.join()

    # --------------------------------------------------------------------------
    # 5. Queue：线程之间传数据的首选（自带锁 + 阻塞 + 背压）
    # --------------------------------------------------------------------------
    print("\n=== 5. Queue 生产者-消费者 ===")
    q: queue.Queue[str | None] = queue.Queue(maxsize=3)

    def producer() -> None:
        for i in range(5):
            q.put(f"任务{i}")       # 队列满时自动阻塞等待
            print(f"  [生产者] 放入 任务{i}，队列大小 {q.qsize()}")
            time.sleep(0.02)
        q.put(None)                  # 哨兵：告诉消费者"没有更多了"

    def consumer() -> None:
        while True:
            item = q.get()           # 队列空时自动阻塞等待
            if item is None:
                break
            print(f"  [消费者] 取出 {item}")
            q.task_done()

    pt = threading.Thread(target=producer)
    ct = threading.Thread(target=consumer)
    pt.start()
    ct.start()
    pt.join()
    ct.join()
    print("  队列用 None 当结束信号，是常见约定")

    # --------------------------------------------------------------------------
    # 6. 死锁：两个锁、加锁顺序相反，就会互相等（这里只讲不跑，跑会卡住）
    # --------------------------------------------------------------------------
    #   lock_a, lock_b = threading.Lock(), threading.Lock()
    #
    #   def f1():
    #       with lock_a:
    #           time.sleep(0.1)
    #           with lock_b:   # 等 f2 放开 lock_b
    #               ...
    #
    #   def f2():
    #       with lock_b:
    #           time.sleep(0.1)
    #           with lock_a:   # 等 f1 放开 lock_a
    #               ...
    #
    #   规避办法：
    #     ① 全局统一加锁顺序（都先 a 后 b）
    #     ② 用 lock.acquire(timeout=1) 给等待设上限
    #     ③ 尽量只持有一把锁；能不用共享状态就别用


if __name__ == "__main__":
    main()


# ==============================================================================
# 什么时候需要锁：
#   多个线程会【写】同一块数据，且写入不是"单步调用"时
#     value += 1 / counter = counter - 1 / 先查再改（check-then-act）→ 要锁
#     list.append / dict[k] = v / queue.put → 本身安全，不用额外加锁
#
# 更省心的思路：尽量不共享
#   · 线程之间只通过 Queue 传消息（本课第 5 节）
#   · 每个线程只处理自己的局部数据，最后再汇总
# ==============================================================================