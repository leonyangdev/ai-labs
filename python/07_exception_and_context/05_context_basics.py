# ==============================================================================
# 上下文管理器（Context Manager）
# 一句话理解：上下文管理器负责"进门前做准备，出门后做清理"，
#            with 语句保证无论正常结束还是中途异常，清理逻辑一定执行。
# ==============================================================================

import os
import tempfile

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