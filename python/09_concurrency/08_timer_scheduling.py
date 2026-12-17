# ==============================================================================
# 定时任务：Timer / sched / schedule / APScheduler / 系统级 crontab
# 按"依赖从轻到重"排列，日常优先用前两种标准库方案
# ==============================================================================

import threading
import time

# ------------------------------------------------------------------------------
# 1. threading.Timer —— 延迟执行一次（类比 JS setTimeout）
# ------------------------------------------------------------------------------
# 单位是秒，可 cancel()，默认非守护线程
def demo_threading_timer():
    print("=== 1. threading.Timer ===")

    def hello():
        print(f"  Timer 触发: {time.strftime('%H:%M:%S')}")

    t = threading.Timer(2.0, hello)
    t.daemon = True
    t.start()

    # cancel 演示
    t2 = threading.Timer(5.0, lambda: print("  不应打印"))
    t2.daemon = True
    t2.start()
    time.sleep(1)
    t2.cancel()

    time.sleep(2.5)


# ------------------------------------------------------------------------------
# 2. sched —— 通用事件调度，可安排多个事件按优先级执行
# ------------------------------------------------------------------------------
def demo_sched():
    import sched

    print("\n=== 2. sched ===")
    scheduler = sched.scheduler(time.time, time.sleep)
    start = time.time()

    def event(name):
        print(f"  事件 {name} 触发，距开始 {time.time() - start:.1f}s")

    scheduler.enter(1.0, 1, event, ("A",))
    scheduler.enter(2.0, 2, event, ("B",))
    scheduler.enter(2.0, 1, event, ("C",))  # 与 B 同时，优先级更高
    scheduler.enter(3.0, 1, event, ("D",))

    scheduler.run()


# ------------------------------------------------------------------------------
# 3. schedule —— 第三方库，轻量周期调度（pip install schedule）
# ------------------------------------------------------------------------------
def demo_schedule():
    print("\n=== 3. schedule ===")
    try:
        import schedule
    except ImportError:
        print("  未安装 schedule，跳过")
        return

    n = 0

    def job():
        nonlocal n
        n += 1
        print(f"  第 {n} 次执行: {time.strftime('%H:%M:%S')}")

    schedule.every(1).seconds.do(job) # 注册:每 1 秒执行一次 job

    while n < 3:
        schedule.run_pending()
        time.sleep(0.1)


# ------------------------------------------------------------------------------
# 4. APScheduler —— 生产级调度（pip install apscheduler）
# ------------------------------------------------------------------------------
def demo_apscheduler():
    print("\n=== 4. APScheduler ===")
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
    except ImportError:
        print("  未安装 apscheduler，跳过")
        return

    sched = BlockingScheduler()
    n = 0

    def job():
        nonlocal n
        n += 1
        print(f"  第 {n} 次执行: {time.strftime('%H:%M:%S')}")
        if n >= 3:
            sched.shutdown(wait=False)

    sched.add_job(job, "interval", seconds=1)
    sched.start()


# ------------------------------------------------------------------------------
# 5. 系统级定时任务 —— crontab / 任务计划程序
# ------------------------------------------------------------------------------
#    Linux/macOS:  crontab -e  添加  0 22 * * * /usr/bin/python3 script.py
#    Windows:      使用"任务计划程序"配置
#    适合长期稳定运行，不依赖 Python 进程常驻


if __name__ == "__main__":
    demo_threading_timer()
    demo_sched()
    demo_schedule()
    demo_apscheduler()