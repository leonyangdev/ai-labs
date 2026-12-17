# ==============================================================================
# 字面量类型 Literal 与字典结构 TypedDict
# 两者都是"把值约束得更具体"的注解，只对静态检查器生效
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Literal：限定只能取某些字面量值
# ------------------------------------------------------------------------------
# Literal[值1, 值2, ...] 表示"类型就是这几个具体的字面量之一"。
#   作用：把取值范围收窄到几个固定值，类似其他语言里的"枚举值"，但只对检查器生效。
#   特点：运行时完全是普通 str/int，不做任何校验，传 "done" 也不会报错，只有检查器告警。
#   适用：参数只允许固定几个取值（状态、模式、排序方向等），且希望保留原始类型（str/int）。
print("=== 1. Literal ===")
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
# 2. TypedDict：给字典的每个 key 规定类型
# ------------------------------------------------------------------------------
# 解决的问题：Python 里用 dict 传数据非常普遍（JSON、配置、接口返回），
#   但普通 dict[str, Any] 完全不知道"有哪些 key、每个 key 是什么类型"，
#   写错 key 名或类型时检查器发现不了。TypedDict 就是给 dict 加"字段契约"。
# 注意：
#   - TypedDict 只是类型声明，运行时 movie 依然是普通 dict，type(movie) 还是 dict；
#   - 它不创建对象、不做运行时校验，key 写错依然能存进去，只有检查器会拦；
#   - 和 class 的区别：class 有实例和行为，TypedDict 只有"键值结构"。
print("\n=== 2. TypedDict ===")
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
cfg: Config = {"host": "localhost"}  # port 可不写
print(cfg)

# 补充：
#   - 想"部分可选、部分必填"，可拆成两个 TypedDict 再用继承组合，
#     或者用 typing.NotRequired / Required 精确标注单个 key；
#   - 运行时读不存在的 key 依旧会抛 KeyError，TypedDict 不会替你兜底。