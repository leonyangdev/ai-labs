
# 1. 基础 for 循环遍历列表
fruits = ["苹果", "香蕉", "橙子"]
print("=== 基础 for 循环 ===")
for fruit in fruits:
    print(fruit)

# 2. 使用 range() 进行数值迭代
print("\n=== range() 迭代 ===")
for i in range(5):       # 0, 1, 2, 3, 4
    print(i, end=" ")
print()

for i in range(2, 8, 2):  # 起始、结束（不包含）、步长
    print(i, end=" ")
print()

# 3. 使用 enumerate() 同时获取索引和值。enumerate() 可以接收任何可迭代对象（Iterable），只要能放进 for 循环里的类型都可以。
print("\n=== enumerate() 迭代 ===")
for index, fruit in enumerate(fruits):
    print(f"索引 {index}: {fruit}")

# 4. 使用 zip() 同时遍历多个序列。zip() 会以最短的序列为准，遍历完短序列就立刻停止
print("\n=== zip() 并行迭代 ===")
names = ["张三", "李四", "王五"]
scores = [95, 87]
for name, score in zip(names, scores):
    print(f"{name}: {score} 分")

# 5. 遍历字典
print("\n=== 遍历字典 ===")
student = {"name": "小明", "age": 20, "city": "北京"}

for key in student:           # 默认遍历 key
    print(key, end=" ")
print()

for value in student.values():  # 遍历 value
    print(value, end=" ")
print()

for key, value in student.items():  # 同时遍历 key 和 value
    print(f"{key} -> {value}")

# 6. 手动使用迭代器 (iter / next)
print("\n=== 手动迭代器 ===")
numbers = [10, 20, 30]
it = iter(numbers)           # 获取迭代器对象
print(next(it))              # 10
print(next(it))              # 20
print(next(it))              # 30
# print(next(it))            # 没有更多元素时会抛出 StopIteration

# 7. 列表推导式（迭代的简洁写法）
print("\n=== 列表推导式 ===")
squares = [x ** 2 for x in range(1, 6)]
print(squares)

# 带条件的列表推导式
evens = [x for x in range(10) if x % 2 == 0]
print(evens)

# 字典推导式
word = "hello"
char_count = {c: word.count(c) for c in word}
print(char_count)

# 8. 使用迭代工具函数
print("\n=== 迭代工具函数 ===")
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
print("cycle:", list(islice(cycled, 6)))   # 取前 6 个

# 9. 自定义可迭代类
print("\n=== 自定义可迭代类 ===")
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

# 10. while 循环迭代
print("\n=== while 循环迭代 ===")
total = 0
n = 1
while n <= 5:
    total += n
    n += 1
print(f"1 到 5 的和: {total}")


# 11. 生成器（generator）
print("\n=== 生成器 ===")
def squares():
    for n in range(1, 6):
        yield n ** 2

for square in squares():
    print(square)
print()