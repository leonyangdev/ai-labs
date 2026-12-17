# ==============================================================================
# 类型别名、NewType、Callable
# 三个都和"给类型起名字"有关，但用途完全不同
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 类型别名 Type Alias：给复杂类型起个短名字
# ------------------------------------------------------------------------------
print("=== 1. 类型别名 ===")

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
# 2. NewType：给类型起一个"新名字"，用于区分语义
# ------------------------------------------------------------------------------
# 注意：NewType 不是定义一个新类！它返回的是一个"可调用对象"（运行时就是原样返回的恒等函数）。
#   - UserId(1001) 不会创建新实例，返回的仍然是 int 1001，type(uid) 还是 int，零运行时开销。
#   - 它只对类型检查器（mypy / pyright）有意义：检查器会把 UserId、OrderId 当成 int 的"子类型"，
#     从而在编码期拦住"把订单 ID 传给需要用户 ID 的函数"这类语义混淆 bug。
#   - 运行时这些检查不生效，传错类型依然能跑，只是检查器会告警。
print("\n=== 2. NewType ===")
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
print(get_user(uid))  # OK
# 检查器会告警：OrderId 不能当 UserId 用（运行时还是 int，不影响执行）
# get_user(OrderId(2002))
# 检查器也会告警：裸 int 不能直接当 UserId
# get_user(1001)


# ------------------------------------------------------------------------------
# 3. Callable：函数类型注解
# ------------------------------------------------------------------------------
# Callable 用来给"函数"本身做类型注解，格式是：
#     Callable[[参数类型1, 参数类型2, ...], 返回值类型]
#   - 方括号里第一个元素是"参数类型列表"，必须是列表（不能写 Callable[int, str] 这种）
#   - 逗号后面是返回值类型
# 它也属于"注解"，运行时不做检查，只给 mypy / pyright 用。
# 对比：普通函数注解描述"参数是什么类型"，Callable 描述"传进来的函数长什么样"。
print("\n=== 3. Callable ===")
from typing import Callable


# 这里的 func 不是普通值，而是一个"接收两个 int、返回 int"的函数
# 只要传进来的函数签名匹配，就能用；不匹配时检查器会告警
def apply(func: Callable[[int, int], int], a: int, b: int) -> int:
    """Callable[[参数类型...], 返回类型] 描述一个函数"""
    return func(a, b)


# 传加法 lambda：签名 (int, int) -> int，匹配
print(apply(lambda x, y: x + y, 3, 5))  # 8
# 传乘法 lambda：同样匹配，说明 Callable 只约束"形状"，不约束具体实现
print(apply(lambda x, y: x * y, 3, 5))  # 15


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