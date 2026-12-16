# ==============================================================================
# Python 函数特性详解
# ==============================================================================


# ------------------------------------------------------------------------------
# 1. 函数的定义与调用
# ------------------------------------------------------------------------------
def greet(name):
    """问候函数：接收名字并打印问候语"""
    print(f"你好, {name}!")


greet("小明")  # 调用函数


# ------------------------------------------------------------------------------
# 2. 函数的参数类型
# ------------------------------------------------------------------------------

# 2.1 位置参数：最常见的方式，按顺序传入
def add(a, b):
    return a + b


print(add(3, 5))  # 8

# 2.2 默认参数：给参数设置默认值，调用时可省略
def introduce(name, age=18, city="北京"):
    print(f"我叫{name}, {age}岁, 来自{city}")


introduce("小红")                     # 使用 age 和 city 的默认值
introduce("小红", 25)                  # 覆盖 age
introduce("小红", city="上海")         # 关键字方式覆盖 city

# 2.3 关键字参数：通过参数名传递，顺序无关
def divide(a, b):
    return a / b


print(divide(a=10, b=2))
print(divide(b=2, a=10))  # 顺序调换也可以

# 2.4 *args：接收任意数量的位置参数（元组）
def sum_all(*args):
    print(f"接收的位置参数: {args}，类型: {type(args)}")
    return sum(args)


print(sum_all(1, 2, 3, 4, 5))  # 15

# 2.5 **kwargs：接收任意数量的关键字参数（字典）
def show_info(**kwargs):
    print(f"接收的关键字参数: {kwargs}，类型: {type(kwargs)}")
    for key, value in kwargs.items():
        print(f"  {key}: {value}")


show_info(name="小明", age=20, hobby="编程")

# 2.6 参数组合（注意顺序：位置 -> 默认 -> *args -> **kwargs）
def complex_func(a, b=10, *args, **kwargs):
    print(f"a={a}, b={b}, args={args}, kwargs={kwargs}")


complex_func(1, 2, 3, 4, x=5, y=6)

# 2.7 强制位置 / 强制关键字参数 （ / 和 * ）
# / 左边的参数，只能用位置传参；* 右边的参数，只能用关键字传参。
def func(a, /, b, *, c):
    print(f"a={a}, b={b}, c={c}")

func(1, 2, c=3)      # 正确
func(1, b=2, c=3)    # 正确
# func(a=1, b=2, c=3)  报错：a 不能用关键字传
# func(1, 2, 3)        报错：c 必须用关键字传

# ------------------------------------------------------------------------------
# 3. 函数的返回值
# ------------------------------------------------------------------------------

# 3.1 返回单个值
def square(x):
    return x ** 2


print(square(7))  # 49

# 3.2 返回多个值（实际上返回的是元组）
def min_max(numbers):
    return min(numbers), max(numbers)


smallest, largest = min_max([3, 1, 4, 1, 5, 9, 2, 6])
print(f"最小值: {smallest}, 最大值: {largest}")

# 3.3 没有 return 时默认返回 None
def do_nothing():
    pass


result = do_nothing()
print(result is None)  # True


# ------------------------------------------------------------------------------
# 4. 变量作用域（局部 vs 全局）
# ------------------------------------------------------------------------------
global_var = "我是全局变量"


def scope_demo():
    local_var = "我是局部变量"
    print(local_var)
    print(global_var)  # 可以读取全局变量


scope_demo()
print(global_var)
# print(local_var)  # 报错: local_var 未定义

# 使用 global 关键字在函数内修改全局变量
count = 0


def increment():
    global count
    count += 1


increment()
increment()
print(count)  # 2


# ------------------------------------------------------------------------------
# 5. 递归函数
# ------------------------------------------------------------------------------

# 5.1 计算阶乘
def factorial(n):
    if n <= 1:
        return 1
    return n * factorial(n - 1)


print(factorial(5))  # 120 (5*4*3*2*1)

# 5.2 斐波那契数列
def fibonacci(n):
    if n <= 1:
        return n
    return fibonacci(n - 1) + fibonacci(n - 2)


print([fibonacci(i) for i in range(10)])  # [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]


# ------------------------------------------------------------------------------
# 6. Lambda 表达式（匿名函数）
# ------------------------------------------------------------------------------

# 6.1 基本语法: lambda 参数: 表达式
square_lambda = lambda x: x ** 2
print(square_lambda(5))  # 25

# 6.2 多参数 Lambda
add_lambda = lambda a, b: a + b
print(add_lambda(3, 4))  # 7

# 6.3 常见用法：作为高阶函数的参数
numbers = [1, 2, 3, 4, 5]

# map(): 对每个元素应用函数
doubled = list(map(lambda x: x * 2, numbers))
print(doubled)  # [2, 4, 6, 8, 10]

# filter(): 过滤满足条件的元素
evens = list(filter(lambda x: x % 2 == 0, numbers))
print(evens)  # [2, 4]

# sorted(): 自定义排序规则
students = [("小明", 85), ("小红", 92), ("小刚", 78)]
sorted_students = sorted(students, key=lambda s: s[1], reverse=True)
print(sorted_students)  # [('小红', 92), ('小明', 85), ('小刚', 78)]


# ------------------------------------------------------------------------------
# 7. 高阶函数（函数作为参数或返回值）
# ------------------------------------------------------------------------------

def apply_operation(func, x, y):
    """接收一个函数和两个值，应用函数并返回结果"""
    return func(x, y)


def multiply(a, b):
    return a * b


print(apply_operation(multiply, 4, 5))  # 20
print(apply_operation(lambda a, b: a ** b, 2, 3))  # 8


# ------------------------------------------------------------------------------
# 8. 常用内置函数
# ------------------------------------------------------------------------------

# 8.1 len() - 获取长度
print(len("Python"))  # 6
print(len([1, 2, 3]))  # 3

# 8.2 range() - 生成数字序列
print(list(range(5)))        # [0, 1, 2, 3, 4]
print(list(range(2, 8)))    # [2, 3, 4, 5, 6, 7]
print(list(range(0, 10, 2))) # [0, 2, 4, 6, 8]

# 8.3 enumerate() - 同时获取索引和值
fruits = ["苹果", "香蕉", "橙子"]
for index, fruit in enumerate(fruits):
    print(f"索引 {index}: {fruit}")

# 8.4 zip() - 将多个序列打包在一起
names = ["小明", "小红", "小刚"]
scores = [85, 92, 78]
for name, score in zip(names, scores):
    print(f"{name} 得分: {score}")

# 8.5 abs() - 绝对值
print(abs(-42))  # 42

# 8.6 round() - 四舍五入
print(round(3.14159, 2))  # 3.14

# 8.7 isinstance() - 类型检查
print(isinstance(42, int))      # True
print(isinstance("hello", str))  # True

# 8.8 type() - 获取类型
print(type(3.14))  # <class 'float'>

# 8.9 all() / any() - 检查条件
print(all([True, True, False]))   # False (全部为 True 才返回 True)
print(any([True, False, False]))  # True  (任一为 True 就返回 True)


# ------------------------------------------------------------------------------
# 9. 文档字符串（Docstring）
# ------------------------------------------------------------------------------
def calculate_bmi(weight, height):
    """
    计算 BMI（身体质量指数）

    参数:
        weight: 体重，单位 kg
        height: 身高，单位 m

    返回:
        BMI 数值（保留一位小数）
    """
    bmi = weight / (height ** 2)
    return round(bmi, 1)


print(calculate_bmi(65, 1.75))  # 21.2
print(calculate_bmi.__doc__)    # 用 __doc__ 查看文档字符串


# ------------------------------------------------------------------------------
# 10. 闭包（函数内部返回函数，并记住外部变量）
# ------------------------------------------------------------------------------
def make_counter():
    """返回一个计数器函数，每次调用加 1"""
    count = 0

    def counter():
        nonlocal count  # 修改外层函数的局部变量
        count += 1
        return count

    return counter


counter_a = make_counter()
counter_b = make_counter()
print(counter_a())  # 1
print(counter_a())  # 2
print(counter_b())  # 1（各自独立的状态）


def make_multiplier(n):
    """返回一个乘以 n 的函数"""
    return lambda x: x * n


double = make_multiplier(2)
triple = make_multiplier(3)
print(double(10), triple(10))  # 20 30


# ------------------------------------------------------------------------------
# 11. 装饰器（不修改原函数代码，给它增加额外功能）
# ------------------------------------------------------------------------------
import time
from functools import wraps


def timer(func):
    """统计函数执行耗时的装饰器"""

    @wraps(func)  # 保留原函数的 __name__、__doc__ 等信息
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"{func.__name__} 执行耗时: {elapsed:.4f}s")
        return result

    return wrapper


@timer
def slow_add(a, b):
    """一个故意变慢的加法"""
    time.sleep(0.1)
    return a + b


print(slow_add(1, 2))
print(slow_add.__name__)  # slow_add（@wraps 保留了名字）

# 带参数的装饰器：本质是"返回装饰器的函数"
def retry(times=3):
    """失败后自动重试的装饰器"""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    print(f"第 {attempt} 次失败: {e}")
                    if attempt == times:
                        raise
            return None

        return wrapper

    return decorator


call_times = {"n": 0}


@retry(times=3)
def unstable_request():
    """前两次抛出异常，第三次成功"""
    call_times["n"] += 1
    if call_times["n"] < 3:
        raise RuntimeError("网络抖动")
    return "请求成功"


print(unstable_request())


# ------------------------------------------------------------------------------
# 12. 类型注解（Type Hints）
# ------------------------------------------------------------------------------
def format_message(role: str, content: str, tokens: int = 0) -> dict:
    """类型注解不影响运行，但能提升可读性和 IDE 提示"""
    return {"role": role, "content": content, "tokens": tokens}


print(format_message("user", "你好"))


def sum_scores(scores: list[float]) -> float:
    """Python 3.9+ 可以直接用 list[float] 这种写法"""
    return sum(scores)


print(sum_scores([88.5, 92.0, 79.5]))


# 也可用 Optional / Union 表达"可能为 None"或"多种类型"
# 注意：Optional[X] 本质上就是 Union[X, None]
from typing import Optional, Union


def find_user(user_id: int) -> Optional[dict]:
    users = {1: {"id": 1, "name": "小明"}}
    return users.get(user_id)


print(find_user(1))
print(find_user(999))  # None

# Union[X, Y]：参数或返回值可以是多种类型之一
def to_text(value: Union[int, float, str]) -> str:
    """数字或字符串都可以转成文本"""
    return str(value)


print(to_text(42))
print(to_text(3.14))
print(to_text("hello"))

# Union 用 | 的简写（Python 3.10+），与 Union[int, str] 等价
def parse_id(value: int | str) -> int:
    return int(value)


print(parse_id(7))
print(parse_id("123"))

# Union 也能直接用在函数签名里表示"多个函数类型"的返回值，例如：
# 返回 dict 或 None，用 Optional[dict] 比 Union[dict, None] 更直观
def load_config(path: Union[str, None] = None) -> Union[dict, None]:
    """等价于 Optional[dict]，两种写法都可以"""
    if path is None:
        return None
    return {"path": path}


print(load_config())
print(load_config("./config.json"))


# ------------------------------------------------------------------------------
# 12. 可变参数陷阱
# ------------------------------------------------------------------------------

def add_message(message, messages=[]):
    messages.append(message)
    return messages

# 定义函数时：Python 创建了一个空列表 []，并将它绑定为 add_message 函数对象的默认参数（存放在 add_message.__defaults__ 中）

print(add_message("hello")) # ["hello"]
print(add_message.__defaults__) # ["hello"]
print(add_message("world")) # ["hello", "world"]

# 正确写法
def add_message2(message, messages=None):
    if messages is None:
        messages = []
    messages.append(message)
    return messages
