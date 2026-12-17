# ==============================================================================
# 协程对象、await、create_task
# 三个概念串起来就是"异步任务是怎么被调度起来的"
# ==============================================================================

import asyncio

# ------------------------------------------------------------------------------
# 1. async def 定义的是"协程函数"，调用它不会执行
# ------------------------------------------------------------------------------
# 这是初学最大的坑：async def 的函数被调用后，返回的是一个"协程对象"，
# 必须 await 它（或交给事件循环）才真正开始执行。
print("=== 1. 协程对象 ===")


async def say_hello():
    print("  hello 开始")
    await asyncio.sleep(0.1)
    print("  hello 结束")
    return "done"


async def coroutine_demo():
    coro = say_hello()  # 只创建协程对象，函数体一行都没执行
    print(f"  调用后的类型: {type(coro).__name__}")
    print(f"  状态: {asyncio.iscoroutine(coro)}")

    result = await coro  # 真正执行在这里
    print(f"  返回值: {result}")


asyncio.run(coroutine_demo())


# ------------------------------------------------------------------------------
# 2. 忘记 await 会怎样
# ------------------------------------------------------------------------------
print("\n=== 2. 忘记 await ===")


async def forgotten():
    coro = say_hello()  # 创建了但没 await，函数体不会执行
    print(f"  协程已创建: {asyncio.iscoroutine(coro)}")

    # 必须手动关闭，或者 await 它，否则 Python 会报 "coroutine was never awaited"
    coro.close()


asyncio.run(forgotten())


# ------------------------------------------------------------------------------
# 3. await 的本质：把控制权交回事件循环
# ------------------------------------------------------------------------------
# await 一个耗时操作时，当前协程会"挂起"，事件循环去跑别的任务，
# 等这个操作好了再回来继续。这就是异步能并发的根本原因。
print("\n=== 3. await 的切换过程 ===")

# 这里可以保证的是：A 第二轮开始一定是在 A 第一轮结束之后，可以把 A 任务看作是循环了两次，这样看上去更加直观

"""
print(f"  [A] 第 1 轮开始")
await asyncio.sleep(0.05)  # 这里让出控制权，别的任务可以插进来
print(f"  [A] 第 1 轮结束")

print(f"  [A] 第 2 轮开始")
await asyncio.sleep(0.05)  # 这里让出控制权，别的任务可以插进来
print(f"  [A] 第 2 轮结束")
"""


async def worker(name: str, rounds: int):
    for i in range(rounds):
        print(f"  [{name}] 第 {i + 1} 轮开始")
        await asyncio.sleep(0.05)  # 这里让出控制权，别的任务可以插进来
        print(f"  [{name}] 第 {i + 1} 轮结束")


async def interleave():
    # 两个任务交替执行，输出会交错 —— 证明它们是"并发"而非"串行"
    await asyncio.gather(worker("A", 2), worker("B", 2))


asyncio.run(interleave())


# ------------------------------------------------------------------------------
# 4. create_task：把协程丢到后台跑，不阻塞当前流程
# ------------------------------------------------------------------------------
# gather 会等所有任务完成；create_task 则是"提交后立刻往下走"
print("\n=== 4. create_task ===")


async def background_job(name: str, delay: float) -> str:
    await asyncio.sleep(delay)
    print(f"  [后台] {name} 完成")
    return name


async def task_demo():
    task = asyncio.create_task(background_job("清理缓存", 0.1))
    print("  任务已提交，我继续做别的事")
    print("  做点别的...")
    result = await task  # 需要结果时再 await 它
    print(f"  拿到结果: {result}")


asyncio.run(task_demo())