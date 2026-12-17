# ==============================================================================
# Protocol / Any / 泛型：结构化类型、关闭检查、类型参数化
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Protocol：结构化子类型（鸭子类型的静态检查）
# ------------------------------------------------------------------------------
# 先理解两种类型系统：
#   名义类型（nominal）：必须显式继承，才算是"同类"。比如 class Dog(Animal)，
#                        不写继承，检查器就不认 Dog 是 Animal。
#   结构类型（structural）：不看你是谁的儿子，只看你"有没有所需的方法/属性"。
# Protocol 就是 Python 的结构化类型——也就是把"鸭子类型"写进了静态检查。
#
# 对比继承：那里靠"血缘"，这里靠"长相"。
# 好处：不需要为了满足类型检查去改第三方类的继承关系（尤其无法修改的库）。
print("=== 1. Protocol ===")
from typing import Protocol


# 声明一个"协议"：只要具备 speak() -> str 这个能力，就算 Speaker
# 它本身不提供实现（... 是空方法体），只定义"契约长什么样"
class Speaker(Protocol):
    """只要对象有 speak() 方法返回 str，就被认为是 Speaker，无需显式继承"""

    def speak(self) -> str: ...


# 下面的 Dog / Robot 都"没有继承 Speaker"，但它们都有 speak() -> str，
# 所以检查器会认为它们满足 Speaker 协议（结构化匹配）
class Dog:
    def speak(self) -> str:
        return "汪汪"


class Robot:
    def speak(self) -> str:
        return "你好人类"


# 参数标注为 Speaker：任何"长得像 Speaker"的对象都能传进来
def make_it_speak(s: Speaker) -> str:
    return s.speak()


print(make_it_speak(Dog()))  # 无需继承 Speaker 也能传
print(make_it_speak(Robot()))

# 补充：
#   - 违反协议检查器才会告警，例如传一个没有 speak() 的 int 给 make_it_speak；
#   - 若想在运行时用 isinstance 判断，需要加 @runtime_checkable 装饰器
#     （而且运行时只检查"方法是否存在"，不校验签名）；
#   - 常见用途：描述"可迭代""可调用""支持 close()"等能力，比继承更轻量。


# ------------------------------------------------------------------------------
# 2. Any：关闭类型检查（慎用）
# ------------------------------------------------------------------------------
print("\n=== 2. Any ===")
from typing import Any


def process(data: Any) -> Any:
    """Any 表示任意类型，检查器不再告警，等于放弃类型安全"""
    return data


print(process("anything"))
print(process(123))


# ------------------------------------------------------------------------------
# 3. 泛型：泛型函数与泛型类
# ------------------------------------------------------------------------------
print("\n=== 3. 泛型 ===")

# 3.1 传统写法：TypeVar + 泛型函数
from typing import TypeVar

T = TypeVar("T")


def first(items: list[T]) -> T:
    """返回列表第一个元素，类型 T 由调用时传入的列表元素类型决定"""
    return items[0]


print(first([1, 2, 3]))  # T = int
print(first(["a", "b"]))  # T = str


# 3.2 泛型类：继承 Generic[T]
from typing import Generic


class Stack(Generic[T]):
    def __init__(self) -> None:
        self._data: list[T] = []

    def push(self, item: T) -> None:
        self._data.append(item)

    def pop(self) -> T:
        return self._data.pop()


s: Stack[int] = Stack()
s.push(1)
s.push(2)
print(s.pop())  # 2


# 3.3 Python 3.12+ 新式泛型语法（PEP 695），更简洁
# 泛型函数
def first2[T](items: list[T]) -> T:
    return items[0]


# 泛型类
class Queue[T]:
    def __init__(self) -> None:
        self._data: list[T] = []

    def enqueue(self, item: T) -> None:
        self._data.append(item)

    def dequeue(self) -> T:
        return self._data.pop(0)


q: Queue[str] = Queue()
q.enqueue("任务A")
q.enqueue("任务B")
print(q.dequeue())  # 任务A