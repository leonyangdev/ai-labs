# ==============================================================================
# 数值类型与类型转换
# int / float / complex / bool / NoneType 的基本用法与相互转换
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 数值类型
# ------------------------------------------------------------------------------
age = 18
temperature = 36.5
complex_data = 3 + 4j
is_right = False

print(type(age))          # <class 'int'> 整数类型
print(type(temperature))  # <class 'float'> 浮点数类型
print(type(complex_data))  # <class 'complex'> 复数类型
print(type(is_right))     # <class 'bool'> 布尔类型，bool 是 int 的子类

print(isinstance(is_right, bool))  # True
print(isinstance(is_right, int))   # True, 因为 bool 是 int 的子类

# bool 与 None 也是独立类型
stream = True
print(type(stream))  # <class 'bool'>

result = None
print(type(result))  # <class 'NoneType'>

# 整数与浮点混算，结果自动升级为 float
test = 1.1 + 2
print(type(test))  # <class 'float'>


# ------------------------------------------------------------------------------
# 2. 类型转换
# ------------------------------------------------------------------------------
# int() 转整数、float() 转浮点、complex() 转复数、str() 转字符串、bool() 转布尔
print(int("123"))       # 123
print(int(123.45))      # 123（直接截断小数，不四舍五入）
print(float("123.45"))  # 123.45
print(float(100))       # 100.0
print(complex("1+2j"))  # (1+2j)
print(str(123))         # "123"

# bool()：0、空容器、空字符串、None 都会转成 False
print(bool(123))      # True
print(bool("False"))  # True，非空字符串都是 True
print(bool(None))     # False
print(bool({}))       # False
print(bool(0))        # False
print(bool(""))       # False
print(bool([]))       # False