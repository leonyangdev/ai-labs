# ==============================================================================
# 注解的实际用途：运行时读取、dataclass、Pydantic、检查工具
# 前面几节讲"怎么写注解"，这一节讲"注解能被谁用起来"
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 运行时读取注解：typing.get_type_hints
# ------------------------------------------------------------------------------
print("=== 1. 运行时读取注解 ===")
from typing import get_type_hints


def sample(x: int, y: str) -> bool:
    return True


hints = get_type_hints(sample)
for name, typ in hints.items():
    print(f"  {name}: {typ}")


# ------------------------------------------------------------------------------
# 2. 与 dataclass 配合（注解即字段声明）
# ------------------------------------------------------------------------------
# 先澄清一个容易混的术语（"注解" vs "注释"，只差一个字）：
#   注释 comment       ：# 开头的说明文字，解释器直接忽略，对程序毫无影响
#   注解 annotation    ：name: str 里冒号后面的 str，即"类型注解"
#                        它会被记录到 __annotations__ 字典里，但不会校验、也不会创建属性
# 所以"注解即字段声明"的意思是：类体里的 name: str、price: float 这几行，
# 在 dataclass 眼里就是"这个类有哪些字段、各是什么类型"的清单。
#
# 本节回答两个问题：
#   ① p 是什么？      p 是 Product 的一个"实例（对象）"
#   ② 注解有何用？    注解本身什么都不干；是 @dataclass 把注解当"字段清单"读走，再照着清单生成代码
#
# 把这两件事拆开看，就很清楚了：
#
#   (a) 只写注解、不写 @dataclass：
#       name: str 只是被记录在类的 __annotations__ 里，不会创建属性，也不会生成 __init__。
#       这时 Product("苹果", 5.0, 10) 会直接报 TypeError: takes no arguments，
#       p.name 也会报 AttributeError。—— 这正是上一节说的"注解不影响运行时"。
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
print("\n=== 2. dataclass + 类型注解 ===")
from dataclasses import dataclass


@dataclass  # 让下面的注解从"纯元数据"变成"真实字段 + 自动生成 __init__/__repr__/__eq__"
class Product:
    name: str       # 声明字段 name，类型 str（类型只给检查器看，运行时不校验）
    price: float    # 声明字段 price，类型 float
    stock: int = 0  # 声明字段 stock，类型 int，默认值 0 → 调用时可以不传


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
# 3. 框架实践：Pydantic 的 BaseModel 同样是"读注解生成代码"
# ------------------------------------------------------------------------------
print("\n=== 3. Pydantic 模型 ===")
from pydantic import BaseModel


class UserRead(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool


# BaseModel 会读取上面四个注解，自动生成校验逻辑、__init__、序列化方法等
user = UserRead(id=1, name="小明", email="a@b.com", is_active=True)
print(user)

# 注意：类本身也是对象（type 的实例）
print(type(UserRead))
print(isinstance(UserRead, type))  # True


# ------------------------------------------------------------------------------
# 4. 类型检查工具简介（本环境未安装，仅说明）
# ------------------------------------------------------------------------------
print("\n=== 4. 类型检查工具 ===")
print("注解本身不报错，需要工具才能检查出来：")
print("  mypy:    pip install mypy    →  mypy 01_annotations_basics.py")
print("  pyright: pip install pyright →  pyright 01_annotations_basics.py")
print("  ruff:    pip install ruff    →  ruff check --select E,F 01_annotations_basics.py")
print("这些工具会在不运行代码的情况下，扫描出类型不匹配的地方。")