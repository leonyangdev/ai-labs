
# ==============================================================================
# Python 类型注解（Type Hints）
# 注意：类型注解只是给人和静态检查工具（mypy / pyright）看的元数据，
#       不会在运行时强制检查，传错类型依然能跑（只是检查器会告警）。
# ==============================================================================


# ------------------------------------------------------------------------------
# 1. 变量注解与函数注解的基本写法
# ------------------------------------------------------------------------------
print("=== 1. 基本注解写法 ===")

# 变量注解：变量名: 类型 = 值
name: str = "小明"
age: int = 20
height: float = 1.75
is_student: bool = True

print(f"{name}, {age}, {height}, {is_student}")

# 函数注解：参数: 类型，-> 返回值类型
def greet(person: str, times: int = 1) -> str:
    return f"你好，{person}！" * times


print(greet("小红", 2))


# ------------------------------------------------------------------------------
# 2. 类型注解不影响运行时（只是元数据）
# ------------------------------------------------------------------------------
print("\n=== 2. 注解不强制运行时检查 ===")


def add(a: int, b: int) -> int:
    return a + b


# 传字符串也能运行，Python 不会因为注解报错
print(add("a", "b"))  # 输出 ab，运行时完全正常（只是检查器会告警）


# 可以用 __annotations__ 看到注解信息，它以字典形式存着
print(f"add 的注解: {add.__annotations__}")


# ------------------------------------------------------------------------------
# 3. 容器类型：list / dict / tuple / set（Python 3.9+ 直接用小写内置类型）
# ------------------------------------------------------------------------------
print("\n=== 3. 容器类型注解 ===")

nums: list[int] = [1, 2, 3]
score_map: dict[str, int] = {"小明": 90, "小红": 85}
point: tuple[int, int] = (10, 20)          # 定长元组：每个位置的类型都写出来
many: tuple[int, ...] = (1, 2, 3, 4)       # 变长元组：... 表示任意多个 int
tags: set[str] = {"python", "ai"}

print(f"list[int]: {nums}")
print(f"dict[str,int]: {score_map}")
print(f"tuple[int,int]: {point}")
print(f"tuple[int,...]: {many}")
print(f"set[str]: {tags}")


# ------------------------------------------------------------------------------
# 4. 联合类型：Union / Optional / |（3.10+）
# ------------------------------------------------------------------------------
print("\n=== 4. 联合类型 ===")
from typing import Union, Optional


def to_string(value: Union[int, float, str]) -> str:
    """Union[X, Y] 表示可以是其中任意一种类型"""
    return str(value)


print(to_string(42), to_string(3.14), to_string("hi"))


def find_user(user_id: int) -> Optional[dict]:
    """Optional[X] 等价于 Union[X, None]，表示可能返回 None"""
    users = {1: {"name": "小明"}}
    return users.get(user_id)


print(f"id=1: {find_user(1)}")
print(f"id=999: {find_user(999)}")  # None


def parse(value: int | str) -> int:
    """Python 3.10+ 可以用 | 直接写联合类型，最简洁"""
    return int(value)


print(parse(7), parse("123"))


# ------------------------------------------------------------------------------
# 5. 类型别名 Type Alias
# ------------------------------------------------------------------------------
print("\n=== 5. 类型别名 ===")

# 传统写法：把复杂类型赋给一个变量
Vector2D = tuple[float, float]
UserDict = dict[str, str]


def distance(p1: Vector2D, p2: Vector2D) -> float:
    return ((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2) ** 0.5


# :.2f 是格式说明符：.2 表示保留 2 位小数，f 表示用定点小数格式显示（而非科学计数法）
# 完整结构：{值:宽度.精度类型}，这里宽度省略，所以 5.0 会显示为 5.00
print(f"距离: {distance((0, 0), (3, 4)):.2f}")

# Python 3.12+ 新式写法（PEP 695）：用 type 语句声明别名，IDE 支持更好
type Point = tuple[float, float]


def midpoint(a: Point, b: Point) -> Point:
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


print(f"中点: {midpoint((0, 0), (4, 6))}")


# ------------------------------------------------------------------------------
# 6. NewType：给类型起一个"新名字"，用于区分语义
# ------------------------------------------------------------------------------
# 注意：NewType 不是定义一个新类！它返回的是一个"可调用对象"（运行时就是原样返回的恒等函数）。
#   - UserId(1001) 不会创建新实例，返回的仍然是 int 1001，type(uid) 还是 int，零运行时开销。
#   - 它只对类型检查器（mypy / pyright）有意义：检查器会把 UserId、OrderId 当成 int 的"子类型"，
#     从而在编码期拦住"把订单 ID 传给需要用户 ID 的函数"这类语义混淆 bug。
#   - 运行时这些检查不生效，传错类型依然能跑，只是检查器会告警。
print("\n=== 6. NewType ===")
from typing import NewType

# NewType(名字, 底层类型)：给 int 起两个语义不同的别名
UserId = NewType("UserId", int)
OrderId = NewType("OrderId", int)
# UserId 和 OrderId 底层都是 int，但检查器认为它们是不同类型，不能混用


def get_user(uid: UserId) -> str:
    return f"用户 {uid}"


# UserId(1001) 是"构造器语法"：把裸 int 显式标记成 UserId 类型
# 运行时 uid 就是 1001（同一个对象），只是类型被标记成了 UserId
uid = UserId(1001)
print(get_user(uid))          # OK
# 检查器会告警：OrderId 不能当 UserId 用（运行时还是 int，不影响执行）
# get_user(OrderId(2002))
# 检查器也会告警：裸 int 不能直接当 UserId
# get_user(1001)


# ------------------------------------------------------------------------------
# 7. Callable：函数类型注解
# ------------------------------------------------------------------------------
# Callable 用来给"函数"本身做类型注解，格式是：
#     Callable[[参数类型1, 参数类型2, ...], 返回值类型]
#   - 方括号里第一个元素是"参数类型列表"，必须是列表（不能写 Callable[int, str] 这种）
#   - 逗号后面是返回值类型
# 它也属于"注解"，运行时不做检查，只给 mypy / pyright 用。
# 对比：普通函数注解描述"参数是什么类型"，Callable 描述"传进来的函数长什么样"。
print("\n=== 7. Callable ===")
from typing import Callable


# 这里的 func 不是普通值，而是一个"接收两个 int、返回 int"的函数
# 只要传进来的函数签名匹配，就能用；不匹配时检查器会告警
def apply(func: Callable[[int, int], int], a: int, b: int) -> int:
    """Callable[[参数类型...], 返回类型] 描述一个函数"""
    return func(a, b)


# 传加法 lambda：签名 (int, int) -> int，匹配
print(apply(lambda x, y: x + y, 3, 5))   # 8
# 传乘法 lambda：同样匹配，说明 Callable 只约束"形状"，不约束具体实现
print(apply(lambda x, y: x * y, 3, 5))   # 15


# 不关心参数时可用 Callable[..., 返回类型]
# ... 表示"任意参数列表"，但返回值类型仍要写；这里 None 表示无返回值
def run_later(func: Callable[..., None]) -> None:
    func()


# 传一个无参 lambda 也可以，因为 ... 允许任意参数形态
run_later(lambda: print("延迟执行"))


# 补充对比：
#   Callable[[], None]        —— 明确要求"零个参数、无返回值"
#   Callable[[int], str]      —— 要求"一个 int 参数、返回 str"
#   Callable[..., int]        —— 参数随意，返回值必须是 int
#   collections.abc.Callable  —— 官方更推荐的泛型版本，用法与 typing.Callable 一致
# 易错点：参数类型必须写成"列表"，Callable[int, str] 是错的，应为 Callable[[int], str]


# ------------------------------------------------------------------------------
# 8. Literal：限定只能取某些字面量值
# ------------------------------------------------------------------------------
# Literal[值1, 值2, ...] 表示"类型就是这几个具体的字面量之一"。
#   作用：把取值范围收窄到几个固定值，类似其他语言里的"枚举值"，但只对检查器生效。
#   特点：运行时完全是普通 str/int，不做任何校验，传 "done" 也不会报错，只有检查器告警。
#   适用：参数只允许固定几个取值（状态、模式、排序方向等），且希望保留原始类型（str/int）。
print("\n=== 8. Literal 字面量类型 ===")
from typing import Literal

# 定义一个 Literal 类型别名，等价于"只能是这三个字符串之一"
Status = Literal["pending", "approved", "rejected"]


# status 参数被约束为 Status，检查器会校验传入值是否在允许范围内
def set_status(order_id: int, status: Status) -> str:
    return f"订单 {order_id} 状态设为 {status}"


# 合法取值：能正常运行，也符合检查器
print(set_status(1, "approved"))

# 反例（默认注释掉，保证脚本能干净跑完）：
#   想看检查器告警，就把下面某行行首的 # 去掉，编辑器会立刻标红；
#   注意：即使去掉 #，运行时也不会报错（Literal 不做运行时校验），脚本照常输出。
# set_status(1, "done")      # 告警：Literal['done'] 与 Status 不兼容
# set_status(1, 1)           # 告警：类型是 int，不是这些字符串


# --- Literal 与 Enum 的区别 ---------------------------------------------------
# Python 确实有 Enum，两者都能表达"固定几个取值"，但定位不同：
#   Literal：纯静态约束，运行时就是普通 str/int，零开销，但拦不住运行时错误
#   Enum：  运行时真实类型，成员是唯一实例，能真正阻止非法值，但需要取 .value / 用成员
# 选择：内部函数签名/接口描述用 Literal；需要运行时强约束、可迭代、可比较时用 Enum。
from enum import Enum


class OrderStatus(Enum):
    """运行时真正的枚举：每个成员都是唯一实例"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


print(f"Enum 成员: {OrderStatus.APPROVED}, 值: {OrderStatus.APPROVED.value}")

# Enum 的运行时可迭代、可校验，这是 Literal 做不到的
print(f"全部状态: {[s.value for s in OrderStatus]}")
# 尝试用非法值构造 Enum 会直接抛异常（运行时强约束）
try:
    OrderStatus("done")
except ValueError as e:
    print(f"Enum 拒绝非法值: {e}")


# 用 Literal 签名的函数也能接收 Enum 的 value
def set_status_by_enum(order_id: int, status: OrderStatus) -> str:
    return set_status(order_id, status.value)


print(set_status_by_enum(2, OrderStatus.PENDING))


# ------------------------------------------------------------------------------
# 9. TypedDict：给字典的每个 key 规定类型
# ------------------------------------------------------------------------------
# 解决的问题：Python 里用 dict 传数据非常普遍（JSON、配置、接口返回），
#   但普通 dict[str, Any] 完全不知道"有哪些 key、每个 key 是什么类型"，
#   写错 key 名或类型时检查器发现不了。TypedDict 就是给 dict 加"字段契约"。
# 注意：
#   - TypedDict 只是类型声明，运行时 movie 依然是普通 dict，type(movie) 还是 dict；
#   - 它不创建对象、不做运行时校验，key 写错依然能存进去，只有检查器会拦；
#   - 和 class 的区别：class 有实例和行为，TypedDict 只有"键值结构"。
print("\n=== 9. TypedDict ===")
from typing import TypedDict


# 像定义类一样声明结构，但实际是给 dict 用的"字段表"
# 这里表示：一个电影字典必须有 name(str)、year(int)、rating(float) 三个 key
class Movie(TypedDict):
    name: str
    year: int
    rating: float


# 用 [] 初始化时，检查器会校验 key 和 value 类型
# 运行到这里 movie 就是普通 dict，完全等价于 {"name": ..., "year": ...}
movie: Movie = {"name": "盗梦空间", "year": 2010, "rating": 9.3}
print(f"{movie['name']} ({movie['year']}) 评分 {movie['rating']}")

# 反例（仅说明检查器会拦什么，已注释）：
# movie2: Movie = {"name": "盗梦空间", "year": "2010"}  # 告警：少 rating、year 类型错
# print(movie["director"])                             # 告警：key 不存在（运行时则报 KeyError）


# total=False 表示所有 key 都是可选的
# 对比：默认 total=True，所有声明的 key 都必须出现
class Config(TypedDict, total=False):
    host: str
    port: int


# 因为 total=False，只给 host 也合法
cfg: Config = {"host": "localhost"}   # port 可不写
print(cfg)

# 补充：
#   - 想"部分可选、部分必填"，可拆成两个 TypedDict 再用继承组合，
#     或者用 typing.NotRequired / Required 精确标注单个 key；
#   - 运行时读不存在的 key 依旧会抛 KeyError，TypedDict 不会替你兜底。


# ------------------------------------------------------------------------------
# 10. Protocol：结构化子类型（鸭子类型的静态检查）
# ------------------------------------------------------------------------------
# 先理解两种类型系统：
#   名义类型（nominal）：必须显式继承，才算是"同类"。比如 class Dog(Animal)，
#                        不写继承，检查器就不认 Dog 是 Animal。
#   结构类型（structural）：不看你是谁的儿子，只看你"有没有所需的方法/属性"。
# Protocol 就是 Python 的结构化类型——也就是把"鸭子类型"写进了静态检查。
#
# 对比第 5 节的 ABC/继承：那里靠"血缘"，这里靠"长相"。
# 好处：不需要为了满足类型检查去改第三方类的继承关系（尤其无法修改的库）。
print("\n=== 10. Protocol ===")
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


print(make_it_speak(Dog()))    # 无需继承 Speaker 也能传
print(make_it_speak(Robot()))

# 补充：
#   - 违反协议检查器才会告警，例如传一个没有 speak() 的 int 给 make_it_speak；
#   - 若想在运行时用 isinstance 判断，需要加 @runtime_checkable 装饰器
#     （而且运行时只检查"方法是否存在"，不校验签名）；
#   - 常见用途：描述"可迭代""可调用""支持 close()"等能力，比继承更轻量。


# ------------------------------------------------------------------------------
# 11. Any：关闭类型检查（慎用）
# ------------------------------------------------------------------------------
print("\n=== 11. Any ===")
from typing import Any


def process(data: Any) -> Any:
    """Any 表示任意类型，检查器不再告警，等于放弃类型安全"""
    return data


print(process("anything"))
print(process(123))


# ------------------------------------------------------------------------------
# 12. 泛型：泛型函数与泛型类
# ------------------------------------------------------------------------------
print("\n=== 12. 泛型 ===")

# 12.1 传统写法：TypeVar + 泛型函数
from typing import TypeVar

T = TypeVar("T")


def first(items: list[T]) -> T:
    """返回列表第一个元素，类型 T 由调用时传入的列表元素类型决定"""
    return items[0]


print(first([1, 2, 3]))     # T = int
print(first(["a", "b"]))    # T = str


# 12.2 泛型类：继承 Generic[T]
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


# 12.3 Python 3.12+ 新式泛型语法（PEP 695），更简洁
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


# ------------------------------------------------------------------------------
# 13. 运行时读取注解：typing.get_type_hints
# ------------------------------------------------------------------------------
print("\n=== 13. 运行时读取注解 ===")
from typing import get_type_hints


def sample(x: int, y: str) -> bool:
    return True


hints = get_type_hints(sample)
for name, typ in hints.items():
    print(f"  {name}: {typ}")


# ------------------------------------------------------------------------------
# 14. 与 dataclass 配合（注解即字段声明）
# ------------------------------------------------------------------------------
# 先澄清一个容易混的术语（"注解" vs "注释"，只差一个字）：
#   注释 comment       ：# 开头的说明文字，解释器直接忽略，对程序毫无影响
#   注解 annotation    ：name: str 里冒号后面的 str，即"类型注解"
#                        它会被记录到 __annotations__ 字典里，但不会校验、也不会创建属性
# 所以"注解即字段声明"的意思是：类体里的 name: str、price: float 这几行，
# 在 dataclass 眼里就是"这个类有哪些字段、各是什么类型"的清单。
#
# 本节回答两个问题：
#   ① p 是什么？      p 是 Product 的一个"实例（对象）"，和第 7 节 Person("小明", 20) 是一回事
#   ② 注解有何用？    注解本身什么都不干；是 @dataclass 把注解当"字段清单"读走，再照着清单生成代码
#
# 把这两件事拆开看，就很清楚了：
#
#   (a) 只写注解、不写 @dataclass：
#       name: str 只是被记录在类的 __annotations__ 里，不会创建属性，也不会生成 __init__。
#       这时 Product("苹果", 5.0, 10) 会直接报 TypeError: takes no arguments，
#       p.name 也会报 AttributeError。—— 这正是第 2 节说的"注解不影响运行时"。
#
#   (b) 同时写了 @dataclass：
#       它读取 __annotations__，自动生成三个方法（等价于你手写这三段）：
#         __init__(self, name, price, stock=0) → 创建实例时给字段赋值
#         __repr__                            → 打印时显示 Product(name='苹果', price=5.0, stock=10)
#         __eq__                              → 两个实例按字段内容比较是否相等
#
#   (c) 只写 @dataclass、不写注解：
#       dataclass 找不到任何字段，生成的 __init__ 不接收参数，传参同样报错。
#
# 一句话：注解 = 字段清单（不会干活），@dataclass = 照着清单自动写代码的机器，两者缺一不可。
print("\n=== 14. dataclass + 类型注解 ===")
from dataclasses import dataclass


@dataclass  # 让下面的注解从"纯元数据"变成"真实字段 + 自动生成 __init__/__repr__/__eq__"
class Product:
    name: str          # 声明字段 name，类型 str（类型只给检查器看，运行时不校验）
    price: float       # 声明字段 price，类型 float
    stock: int = 0     # 声明字段 stock，类型 int，默认值 0 → 调用时可以不传


# 创建实例：调用的是 dataclass 自动生成的 __init__(name, price, stock)
# p 就是 Product 类型的实例，可以直接访问 p.name / p.price / p.stock
p = Product("苹果", 5.0, 10)
print(p)  # 打印走自动生成的 __repr__：Product(name='苹果', price=5.0, stock=10)
print(f"总价: {p.price * p.stock}")

# 不使用 @dataclass 的等价实现
# 注意：类名用 ProductManual，避免与上面的 Product 重名（重名会被检查器报"遮蔽"）
# 这三段方法就是 @dataclass 帮你自动生成的东西
class ProductManual:
    def __init__(self, name: str, price: float, stock: int = 0) -> None:
        self.name = name
        self.price = price
        self.stock = stock

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"name={self.name!r}, price={self.price!r}, stock={self.stock!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ProductManual):
            return NotImplemented
        return (self.name, self.price, self.stock) == (
            other.name,
            other.price,
            other.stock,
        )



# ------------------------------------------------------------------------------
# 15. 类型检查工具简介（本环境未安装，仅说明）
# ------------------------------------------------------------------------------
print("\n=== 15. 类型检查工具 ===")
print("注解本身不报错，需要工具才能检查出来：")
print("  mypy:    pip install mypy    →  mypy 08_type_hints.py")
print("  pyright: pip install pyright →  pyright 08_type_hints.py")
print("  ruff:    pip install ruff    →  ruff check --select E,F 08_type_hints.py")
print("这些工具会在不运行代码的情况下，扫描出类型不匹配的地方。")


# ------------------------------------------------------------------------------
# 16. Annotated：在类型上附加元数据
# ------------------------------------------------------------------------------
# 写法：Annotated[原类型, 元数据1, 元数据2, ...]
#   - 第一个参数是真正的类型，后面的都是"附加说明"；
#   - 类型检查器只看第一个参数，元数据它不管；
#   - 元数据会原样保留下来，运行时可以读出来 —— 框架就是靠它做校验和文档的。
#
# 和 NewType 的区别：
#   NewType("UserId", int)        → 造一个"新类型名"，用来区分语义
#   Annotated[int, "用户 ID"]      → 类型还是 int，只是在它身上挂一条说明
print("\n=== 16. Annotated ===")
from typing import Annotated, get_args, get_origin, get_type_hints

# 1. 基本写法：类型仍是 int，后面挂的是元数据（字符串、数字、对象都可以，可挂多个）
UserId = Annotated[int, "用户 ID"]
Price = Annotated[float, "价格", "单位: 元"]

# 读取方式：推荐 get_origin / get_args（标准 API，类型检查器也认）
#   get_origin(Annotated[int, ...]) → typing.Annotated（说明它是个 Annotated）
#   get_args(...)                   → (int, '用户 ID')，第一个是真实类型，后面是元数据
print(f"UserId 的 get_origin: {get_origin(UserId)}")        # typing.Annotated
print(f"UserId 的 get_args: {get_args(UserId)}")            # (<class 'int'>, '用户 ID')
print(f"真实类型: {get_args(UserId)[0]}, 元数据: {get_args(UserId)[1:]}")
print(f"Price 的元数据: {get_args(Price)[1:]}")             # ('价格', '单位: 元')
# 说明：直接写 UserId.__metadata__ 也能拿到 ('用户 ID',)，
#       但那是私有属性，类型检查器不认识，所以演示里统一用 get_args。


# 2. 用在函数参数上：这里挂一个字典，描述允许的取值区间
def create_user(name: str, age: Annotated[int, {"min": 0, "max": 150}]) -> str:
    return f"{name}，{age} 岁"


print(create_user("小明", 20))

# 3. 运行时读取元数据：get_type_hints 默认会丢掉元数据，必须加 include_extras=True
hints = get_type_hints(create_user, include_extras=True)
print(f"age 的注解: {hints['age']}")
print(f"age 的元数据: {get_args(hints['age'])[1:]}")


# 4. 实际用途：写一个最小校验器，按 Annotated 里的规则校验运行时的真实参数
def check_args(func, **kwargs):
    """读取 Annotated 元数据里的 min/max，做范围校验"""
    type_hints = get_type_hints(func, include_extras=True)
    for param_name, value in kwargs.items():
        annotation = type_hints.get(param_name)
        if annotation is None:
            continue
        # get_args 返回 (真实类型, 元数据1, 元数据2...)
        # 长度 >= 2 才说明用过 Annotated（普通类型如 int 返回空元组）
        args = get_args(annotation)
        if len(args) < 2:
            continue
        for rule in args[1:]:
            if not isinstance(rule, dict):
                continue
            if "min" in rule and value < rule["min"]:
                raise ValueError(f"{param_name}={value} 小于最小值 {rule['min']}")
            if "max" in rule and value > rule["max"]:
                raise ValueError(f"{param_name}={value} 大于最大值 {rule['max']}")
    return func(**kwargs)


print(check_args(create_user, name="小红", age=30))

# 非法值会被真正拦下来 —— 注意这是"运行时的检查"，不是静态告警
try:
    check_args(create_user, name="小刚", age=200)
except ValueError as e:
    print(f"校验失败: {e}")


# 5. 生态中的典型用法（此处不运行，仅示意）：
#   FastAPI : def read_items(q: Annotated[str | None, Query(max_length=50)] = None)
#   Pydantic: class User(BaseModel):
#                 age: Annotated[int, Field(gt=0, lt=150)]
#   这些框架就是读取 __metadata__ 来生成校验逻辑和接口文档的。
#   而 Annotated[int, ...] 对类型检查器来说始终只是 int，不会影响原有类型推断。
