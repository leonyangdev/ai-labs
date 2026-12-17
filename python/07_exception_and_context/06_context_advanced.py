# ==============================================================================
# 上下文管理器进阶：contextmanager 生成器写法、contextlib 工具、事务、async with、ExitStack
# ==============================================================================

import asyncio
import os
import tempfile
import time
from contextlib import ExitStack, closing, contextmanager, redirect_stdout, suppress

# ------------------------------------------------------------------------------
# 1. contextlib.contextmanager：用生成器写上下文管理器
# ------------------------------------------------------------------------------
# 比写类更简洁：yield 之前的代码 = __enter__，yield 之后的代码 = __exit__
print("=== 1. @contextmanager 生成器写法 ===")


@contextmanager
def timer(label):
    """统计代码块耗时的上下文管理器"""
    start = time.perf_counter()
    print(f"[enter] 开始计时: {label}")
    try:
        yield  # 代码块在这里执行；如果块内抛异常，异常会在这里被抛出
    finally:
        # finally 保证清理一定执行（不管块内是否异常）
        print(f"[exit] {label} 耗时: {time.perf_counter() - start:.4f}s")


with timer("模拟耗时任务"):
    time.sleep(0.05)


# ------------------------------------------------------------------------------
# 2. 同时使用多个上下文管理器
# ------------------------------------------------------------------------------
print("\n=== 2. 多个上下文管理器 ===")


class ManagedResource:
    """最小可用的资源类，供本节多处复用"""

    def __init__(self, name):
        self.name = name

    def __enter__(self):
        print(f"[enter] 打开 {self.name}")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print(f"[exit] 关闭 {self.name}")
        return False


# 写法一：一行用逗号并列（Python 3.10+ 还支持加括号换行）
with ManagedResource("资源 A") as a, ManagedResource("资源 B") as b:
    print("同时使用 A 和 B")

# 写法二：等价的嵌套写法（执行顺序：A 进入 → B 进入 → B 退出 → A 退出）
with ManagedResource("资源 C"):
    with ManagedResource("资源 D"):
        print("嵌套写法")


# ------------------------------------------------------------------------------
# 3. contextlib 常用工具：suppress / closing / redirect_stdout
# ------------------------------------------------------------------------------
print("\n=== 3. contextlib 常用工具 ===")

# 3.1 suppress：忽略指定的异常（比 try/except/pass 更简洁）
with suppress(FileNotFoundError):
    open("这个文件肯定不存在.txt", encoding="utf-8")
print("suppress 忽略了 FileNotFoundError")


# 3.2 closing：给只有 close() 方法、没实现上下文协议的对象补上 with 能力
class Connection:
    def close(self):
        print("[closing] 连接已关闭")


with closing(Connection()) as conn:
    print("正在使用连接（对象本身没有 __enter__/__exit__）")


# 3.3 redirect_stdout：临时把 print 的输出重定向到别处（比如收集到字符串里）
from io import StringIO

buffer = StringIO()
with redirect_stdout(buffer):
    print("这句话不会出现在终端")
    print("而是被写进了 StringIO")

print(f"收集到的内容: {buffer.getvalue().strip()!r}")


# ------------------------------------------------------------------------------
# 4. 实战：数据库事务（提交 / 回滚）
# ------------------------------------------------------------------------------
print("\n=== 4. 实战：数据库事务 ===")


class DBTransaction:
    """模拟事务：正常结束提交，出异常回滚"""

    def __enter__(self):
        print("BEGIN（开启事务）")
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is None:
            print("COMMIT（提交事务）")
        else:
            # 实际项目里这里会执行 rollback()
            print(f"ROLLBACK（回滚），原因: {exc_type.__name__}: {exc_value}")
        return False  # 事务管理器不该吞异常，让调用方知道失败了

    def update(self, sql):
        print(f"  执行: {sql}")


with DBTransaction() as tx:
    tx.update("UPDATE users SET name='小明' WHERE id=1")
    print("业务逻辑执行成功")

print("--- 模拟业务失败 ---")
try:
    with DBTransaction() as tx:
        tx.update("UPDATE users SET name='小红' WHERE id=2")
        raise RuntimeError("业务校验失败")
except RuntimeError as e:
    print(f"外层感知到失败: {e}")


# ------------------------------------------------------------------------------
# 5. async with：异步上下文管理器
# ------------------------------------------------------------------------------
# 异步版协议是 __aenter__ / __aexit__，配合 async with 使用
print("\n=== 5. async with ===")


class AsyncResource:
    async def __aenter__(self):
        print("[async enter] 建立异步连接")
        return self

    async def __aexit__(self, exc_type, exc_value, traceback):
        print("[async exit] 关闭异步连接")
        return False

    async def work(self):
        await asyncio.sleep(0.01)  # 模拟异步 IO
        return "异步任务完成"


async def async_main():
    async with AsyncResource() as res:
        print(await res.work())


asyncio.run(async_main())


# ------------------------------------------------------------------------------
# 6. ExitStack：数量不定的上下文管理器
# ------------------------------------------------------------------------------
# 当需要打开的上下文数量在运行时才确定时，用 ExitStack 动态管理
print("\n=== 6. ExitStack ===")

with tempfile.TemporaryDirectory() as tmpdir:
    paths = [os.path.join(tmpdir, f"file{i}.txt") for i in range(3)]

    with ExitStack() as stack:
        # 有多少个路径就 enter 多少个，退出时统一关闭
        files = [stack.enter_context(open(p, "w", encoding="utf-8")) for p in paths]
        for i, f in enumerate(files):
            f.write(f"这是第 {i} 个文件\n")
        print(f"已同时打开 {len(files)} 个文件")

    # 出了 ExitStack，全部自动关闭
    print(f"全部已关闭: {[f.closed for f in files]}")
    print(f"文件内容: {[os.path.getsize(p) for p in paths]} 字节")