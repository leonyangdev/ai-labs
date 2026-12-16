from typing import Annotated, get_args, get_origin, get_type_hints

# 类型检查器将其视为 int，但运行时可以提取出 "正整数" 这个元数据
PositiveInt = Annotated[int, "正整数"]

print(f"UserId 的 get_origin: {get_origin(PositiveInt)}") # UserId 的 get_origin: <class 'typing.Annotated'>

print(f"UserId 的 get_args: {get_args(PositiveInt)}") # UserId 的 get_args: (<class 'int'>, '正整数')

# 2. 用在函数参数上：这里挂一个字典，描述允许的取值区间
def create_user(name: str, age: Annotated[int, {"min": 0, "max": 150}]) -> str:
    return f"{name}，{age} 岁"

print(create_user("小明", 20))

# 3. 运行时读取元数据：get_type_hints 默认会丢掉元数据，必须加 include_extras=True
hints = get_type_hints(create_user, include_extras=True)

print(f"hits: {hints}") # hits: {'name': <class 'str'>, 'age': typing.Annotated[int, {'min': 0, 'max': 150}], 'return': <class 'str'>}

print(f"age 的注解: {hints['age']}") # age 的注解: typing.Annotated[int, {'min': 0, 'max': 150}]

print(f"age 的元数据: {get_args(hints['age'])[1:]}") # age 的元数据: ({'min': 0, 'max': 150},)




X = Annotated[int, "very", "important", "metadata"]
print(X.__metadata__)  # 输出: ('very', 'important', 'metadata')

print(X.__origin__)