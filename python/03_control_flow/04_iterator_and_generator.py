# ==============================================================================
# 迭代器与生成器：itertools 工具、自定义可迭代类、yield
# 共同点：都是"惰性"的——用到时才产出下一个值，不会一次性生成全部数据
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 迭代工具函数：count / cycle
# ------------------------------------------------------------------------------
print("=== 1. itertools 工具函数 ===")
from itertools import count, cycle, islice

"""
count, cycle 都是惰性迭代器，不会立即生成所有元素，而是在需要时才生成。
counter = count(start=1, step=2)  # 安全，瞬间完成

print(next(counter))  # 1
print(next(counter))  # 3
print(next(counter))  # 5


# ❌ 危险 1：直接转成列表（会卡死并撑爆内存）
list(counter)

# ❌ 危险 2：for 循环里没有 break
for n in counter:
    print(n)

"""

# count: 无限递增计数器
counter = count(start=1, step=2)
print("count:", list(islice(counter, 5)))  # 取前 5 个

# cycle: 无限循环序列
cycled = cycle(["A", "B", "C"])
print("cycle:", list(islice(cycled, 6)))  # 取前 6 个


# ------------------------------------------------------------------------------
# 2. 自定义可迭代类：实现 __iter__ 和 __next__
# ------------------------------------------------------------------------------
print("\n=== 2. 自定义可迭代类 ===")


class RangeIterator:
    """一个简单的自定义可迭代类"""

    def __init__(self, start, end):
        self.current = start
        self.end = end

    def __iter__(self):
        return self

    def __next__(self):
        if self.current < self.end:
            value = self.current
            self.current += 1
            return value
        else:
            raise StopIteration


for num in RangeIterator(1, 5):
    print(num, end=" ")
print()


# ------------------------------------------------------------------------------
# 3. 生成器（generator）：用 yield 写迭代器，不用自己维护状态
# ------------------------------------------------------------------------------
print("\n=== 3. 生成器 ===")


def squares():
    for n in range(1, 6):
        yield n ** 2


for square in squares():
    print(square)
print()