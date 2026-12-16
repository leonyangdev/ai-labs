# ==============================================================================
# Python 上下文管理器（Context Manager）
# 一句话理解：上下文管理器负责"进门前做准备，出门后做清理"，
#            with 语句保证无论正常结束还是中途异常，清理逻辑一定执行。
# ==============================================================================

import os
import tempfile
import time
from contextlib import (
    contextmanager,
    closing,
    redirect_stdout,
    suppress,
    ExitStack,
)


# ------------------------------------------------------------------------------
# 1. with 语句的基本用法
# ------------------------------------------------------------------------------
# open() 返回的就是上下文管理器：进入 with 时打开文件，退出 with 时自动关闭
print("=== 1. with 基本用法 ===")

with tempfile.TemporaryDirectory() as tmpdir:
    path = os.path.join(tmpdir, "demo.txt")

    with open(path, "w", encoding="utf-8") as f:
        f.write("hello\n")
        f.write("context manager\n")

    # 出了 with 块，文件已经被自动关闭
    print(f"文件是否已关闭: {f.closed}")

    with open(path, encoding="utf-8") as f:
        print(f.read().strip())

# 临时目录本身也是上下文管理器，出了 with 就被删除
print(f"临时目录还存在吗: {os.path.exists(tmpdir)}")


# ------------------------------------------------------------------------------
# 2. 不用 with 的等价写法（try / finally）
# ------------------------------------------------------------------------------
# with 只是语法糖，等价于 try/finally：保证 close() 一定执行
print("\n=== 2. try/finally 等价写法 ===")

with tempfile.TemporaryDirectory() as tmpdir:
    path = os.path.join(tmpdir, "demo.txt")

    f = open(path, "w", encoding="utf-8")
    try:
        f.write("用 try/finally 手动关闭")
    finally:
        f.close()  # 即使 write 抛异常，这里也会执行
    print(f"手动关闭后: f.closed = {f.closed}")


# ------------------------------------------------------------------------------
# 3. 自定义上下文管理器：__enter__ / __exit__
# ------------------------------------------------------------------------------
# 只要类实现了这两个方法，就能用在 with 里：
#   __enter__：进入 with 时调用，返回值交给 as 后面的变量
#   __exit__ ：退出 with 时调用（一定执行），负责清理
print("\n=== 3. 自定义上下文管理器 ===")


class ManagedResource:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        print(f"[enter] 打开 {self.name}")
        return self  # 这个返回值会赋给 as 后面的变量

    def __exit__(self, exc_type, exc_value, traceback):
        # 三个参数：异常类型、异常值、异常 traceback；没有异常时都是 None
        print(f"[exit] 关闭 {self.name}（异常信息: {exc_type}）")
        return False  # False / None 表示"异常继续往外抛"

    def use(self):
        print(f"正在使用 {self.name}")


with ManagedResource("数据库连接") as res:
    res.use()


# as 拿到的不一定是 self，取决于 __enter__ 返回什么
class Greeting:
    def __enter__(self):
        return "我是 __enter__ 的返回值"

    def __exit__(self, exc_type, exc_value, traceback):
        return False


with Greeting() as msg:
    print(f"as 拿到的值: {msg}")


# ------------------------------------------------------------------------------
# 4. __exit__ 的返回值：控制异常是否被"吞掉"
# ------------------------------------------------------------------------------
# 返回 True  → 异常被抑制，with 外面感觉不到，程序继续执行
# 返回 False → 异常正常向外传播
print("\n=== 4. 异常抑制 ===")


class IgnoreValueError:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            print(f"捕获到 {exc_type.__name__}: {exc_value}，选择吞掉它")
            return True  # True = 吃下异常，不再向外抛
        return False


with IgnoreValueError():
    raise ValueError("这个错误不会传播出去")

print("程序继续往下执行了")


class Reraise:
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        print(f"看到异常 {exc_type.__name__}，但我返回 False，让它继续抛")
        return False


try:
    with Reraise():
        raise RuntimeError("这个错误会传播出去")
except RuntimeError as e:
    print(f"外层捕获到: {e}")


# ------------------------------------------------------------------------------
# 5. contextlib.contextmanager：用生成器写上下文管理器
# ------------------------------------------------------------------------------
# 比写类更简洁：yield 之前的代码 = __enter__，yield 之后的代码 = __exit__
print("\n=== 5. @contextmanager 生成器写法 ===")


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
# 6. 同时使用多个上下文管理器
# ------------------------------------------------------------------------------
print("\n=== 6. 多个上下文管理器 ===")

# 写法一：一行用逗号并列（Python 3.10+ 还支持加括号换行）
with ManagedResource("资源 A") as a, ManagedResource("资源 B") as b:
    print("同时使用 A 和 B")

# 写法二：等价的嵌套写法（执行顺序：A 进入 → B 进入 → B 退出 → A 退出）
with ManagedResource("资源 C"):
    with ManagedResource("资源 D"):
        print("嵌套写法")


# ------------------------------------------------------------------------------
# 7. contextlib 常用工具：suppress / closing / redirect_stdout
# ------------------------------------------------------------------------------
print("\n=== 7. contextlib 常用工具 ===")

# 7.1 suppress：忽略指定的异常（比 try/except/pass 更简洁）
with suppress(FileNotFoundError):
    open("这个文件肯定不存在.txt", encoding="utf-8")
print("suppress 忽略了 FileNotFoundError")


# 7.2 closing：给只有 close() 方法、没实现上下文协议的对象补上 with 能力
class Connection:
    def close(self):
        print("[closing] 连接已关闭")


with closing(Connection()) as conn:
    print("正在使用连接（对象本身没有 __enter__/__exit__）")


# 7.3 redirect_stdout：临时把 print 的输出重定向到别处（比如收集到字符串里）
from io import StringIO

buffer = StringIO()
with redirect_stdout(buffer):
    print("这句话不会出现在终端")
    print("而是被写进了 StringIO")

print(f"收集到的内容: {buffer.getvalue().strip()!r}")


# ------------------------------------------------------------------------------
# 8. 实战：数据库事务（提交 / 回滚）
# ------------------------------------------------------------------------------
print("\n=== 8. 实战：数据库事务 ===")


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
# 9. async with：异步上下文管理器
# ------------------------------------------------------------------------------
# 异步版协议是 __aenter__ / __aexit__，配合 async with 使用
print("\n=== 9. async with ===")

import asyncio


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
# 10. ExitStack：数量不定的上下文管理器
# ------------------------------------------------------------------------------
# 当需要打开的上下文数量在运行时才确定时，用 ExitStack 动态管理
print("\n=== 10. ExitStack ===")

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
