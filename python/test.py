import asyncio

async def worker(name: str, rounds: int):
    for i in range(rounds):
        print(f"  [{name}] 第 {i + 1} 轮开始")
        await asyncio.sleep(0.05)  # 这里让出控制权，别的任务可以插进来
        print(f"  [{name}] 第 {i + 1} 轮结束")


async def interleave():
    # 两个任务交替执行，输出会交错 —— 证明它们是"并发"而非"串行"
    await asyncio.gather(worker("A", 2), worker("B", 2))


asyncio.run(interleave())
