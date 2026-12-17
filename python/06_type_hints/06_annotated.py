# ==============================================================================
# Annotated：在类型上附加元数据
# 框架（FastAPI / Pydantic）就是靠它做参数校验、生成接口文档的
# ==============================================================================

# 写法：Annotated[原类型, 元数据1, 元数据2, ...]
#   - 第一个参数是真正的类型，后面的都是"附加说明"；
#   - 类型检查器只看第一个参数，元数据它不管；
#   - 元数据会原样保留下来，运行时可以读出来 —— 框架就是靠它做校验和文档的。
#
# 和 NewType 的区别：
#   NewType("UserId", int)        → 造一个"新类型名"，用来区分语义
#   Annotated[int, "用户 ID"]      → 类型还是 int，只是在它身上挂一条说明
print("=== 1. 基本写法与读取 ===")
from typing import Annotated, get_args, get_origin, get_type_hints

# 1. 基本写法：类型仍是 int，后面挂的是元数据（字符串、数字、对象都可以，可挂多个）
UserId = Annotated[int, "用户 ID"]
Price = Annotated[float, "价格", "单位: 元"]

# 读取方式：推荐 get_origin / get_args（标准 API，类型检查器也认）
#   get_origin(Annotated[int, ...]) → typing.Annotated（说明它是个 Annotated）
#   get_args(...)                   → (int, '用户 ID')，第一个是真实类型，后面是元数据
print(f"UserId 的 get_origin: {get_origin(UserId)}")  # typing.Annotated
print(f"UserId 的 get_args: {get_args(UserId)}")      # (<class 'int'>, '用户 ID')
print(f"真实类型: {get_args(UserId)[0]}, 元数据: {get_args(UserId)[1:]}")
print(f"Price 的元数据: {get_args(Price)[1:]}")       # ('价格', '单位: 元')
# 说明：直接写 UserId.__metadata__ 也能拿到 ('用户 ID',)，
#       但那是私有属性，类型检查器不认识，所以演示里统一用 get_args。


# ------------------------------------------------------------------------------
# 2. 用在函数参数上：挂一个字典描述允许的取值区间
# ------------------------------------------------------------------------------
print("\n=== 2. 用在函数参数上 ===")


def create_user(name: str, age: Annotated[int, {"min": 0, "max": 150}]) -> str:
    return f"{name}，{age} 岁"


print(create_user("小明", 20))

# 运行时读取元数据：get_type_hints 默认会丢掉元数据，必须加 include_extras=True
hints = get_type_hints(create_user, include_extras=True)
print(f"age 的注解: {hints['age']}")
print(f"age 的元数据: {get_args(hints['age'])[1:]}")


# ------------------------------------------------------------------------------
# 3. 实际用途：写一个最小校验器，按 Annotated 里的规则校验真实参数
# ------------------------------------------------------------------------------
print("\n=== 3. 用元数据做运行时校验 ===")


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


# ------------------------------------------------------------------------------
# 4. 多段元数据与私有属性
# ------------------------------------------------------------------------------
print("\n=== 4. 多段元数据 ===")


X = Annotated[int, "very", "important", "metadata"]
print(X.__metadata__)  # ('very', 'important', 'metadata')
print(X.__origin__)    # <class 'int'>：底层真实类型

PositiveInt = Annotated[int, "正整数"]
print(f"PositiveInt 的 get_origin: {get_origin(PositiveInt)}")  # typing.Annotated
print(f"PositiveInt 的 get_args: {get_args(PositiveInt)}")      # (int, '正整数')


# ------------------------------------------------------------------------------
# 5. 生态中的典型用法（此处不运行，仅示意）
# ------------------------------------------------------------------------------
#   FastAPI : def read_items(q: Annotated[str | None, Query(max_length=50)] = None)
#   Pydantic: class User(BaseModel):
#                 age: Annotated[int, Field(gt=0, lt=150)]
#   这些框架就是读取 __metadata__ 来生成校验逻辑和接口文档的。
#   而 Annotated[int, ...] 对类型检查器来说始终只是 int，不会影响原有类型推断。