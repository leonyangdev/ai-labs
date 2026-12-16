
# ==============================================================================
# Python 对象与内存机制（不含 OOP 语法，仅讲对象、引用、拷贝、GC）
# ==============================================================================

import sys
import copy
import gc
import weakref


# ------------------------------------------------------------------------------
# 1. 一切皆对象：id / type / value
# ------------------------------------------------------------------------------
print("=== 1. 一切皆对象 ===")
# 每个对象都有：身份(id)、类型(type)、值(value)
n = 42
print(f"id={id(n)}, type={type(n).__name__}, value={n}")

# 连函数、类本身也是对象
def hello():
    return "hi"

print(f"函数也是对象: id={id(hello)}, type={type(hello).__name__}")


# ------------------------------------------------------------------------------
# 2. is 与 ==：身份相等 vs 值相等
# ------------------------------------------------------------------------------
print("\n=== 2. is vs == ===")
a = [1, 2, 3]
b = [1, 2, 3]

print(f"a == b: {a == b}")   # True，值相等
print(f"a is b: {a is b}")   # False，不是同一个对象
print(f"id(a)={id(a)}, id(b)={id(b)}")

c = a
print(f"c is a: {c is a}")   # True，c 和 a 指向同一个对象

# 典型坑：判断 None 必须用 is，而不是 ==
x = None
print(f"x is None: {x is None}")  # 推荐写法


# ------------------------------------------------------------------------------
# 3. 变量是"标签"，不是"盒子"——引用语义
# ------------------------------------------------------------------------------
print("\n=== 3. 引用语义 ===")
# 整数是不可变对象，赋值只是让 x 指向新对象，y 不受影响
x = 10
y = x
x = 20
print(f"x={x}, y={y}")  # x=20, y=10

# 列表是可变对象，a 和 b 指向同一个列表，改一个另一个也变
a = [1, 2, 3]
b = a
b.append(4)
print(f"a={a}, b={b}")  # a=[1,2,3,4], b=[1,2,3,4]
print(f"a is b: {a is b}")


# ------------------------------------------------------------------------------
# 4. 可变对象的常见坑：函数默认参数
# ------------------------------------------------------------------------------
print("\n=== 4. 可变对象的坑 ===")
# 默认参数在函数定义时只求值一次，所以多次调用会共享同一个列表！
def bad_add(item, lst=[]):
    lst.append(item)
    return lst


print(bad_add(1))  # [1]
print(bad_add(2))  # [1, 2] —— 不是预期的 [2]，因为默认列表被复用了
print(bad_add(3))  # [1, 2, 3]

# 正确写法：用 None 作为哨兵
def good_add(item, lst=None):
    if lst is None:
        lst = []
    lst.append(item)
    return lst


print(good_add(1))  # [1]
print(good_add(2))  # [2]


# ------------------------------------------------------------------------------
# 5. 不可变 vs 可变对象
# ------------------------------------------------------------------------------
print("\n=== 5. 不可变 vs 可变 ===")
# 不可变：int / str / tuple / frozenset / bool
s = "hello"
print(f"修改前 id: {id(s)}")
s = s + " world"  # 不是原地改，而是创建了新字符串
print(f"修改后 id: {id(s)}")  # id 变了

# tuple 本身不可变，但里面装的可变对象仍可改
t = ([1, 2], [3, 4])
# t[0] = [9]   # 报错：不能替换元组元素
t[0].append(9)  # 但可以修改元素内部
print(f"tuple 内部元素被修改: {t}")

# 小整数缓存：CPython 缓存了 -5 ~ 256 的整数对象
print("\n=== 小整数缓存 ===")
a, b = 100, 100
print(f"100 is 100: {a is b}")  # True，命中缓存

c, d = 1000, 1000
print(f"1000 is 1000: {c is d}")  # 交互式里可能 False，脚本里可能 True（编译期优化）
# 字符串驻留：只含字母数字下划线的短字符串会被驻留
s1 = "hello_world"
s2 = "hello_world"
print(f"'hello_world' is 'hello_world': {s1 is s2}")  # 通常为 True


# ------------------------------------------------------------------------------
# 6. 浅拷贝 vs 深拷贝
# ------------------------------------------------------------------------------
print("\n=== 6. 浅拷贝 vs 深拷贝 ===")
original = [[1, 2], [3, 4], {"a": 1}]

# 浅拷贝：只拷贝最外层，内层元素仍是引用
shallow = copy.copy(original)
# 也可写成 original.copy()、original[:]、list(original)

shallow[0].append(99)          # 改内层对象
print(f"original: {original}")  # original 也变了！因为内层是共享引用
print(f"shallow:  {shallow}")

# 深拷贝：递归拷贝所有层级
original2 = [[1, 2], [3, 4]]
deep = copy.deepcopy(original2)
deep[0].append(99)
print(f"original2: {original2}")  # 不受影响
print(f"deep:      {deep}")


# ------------------------------------------------------------------------------
# 7. 引用计数
# ------------------------------------------------------------------------------
print("\n=== 7. 引用计数 ===")
lst = [1, 2, 3]
# getrefcount 会比预期多 1，因为把 lst 作为参数传进去时又增加了一次引用
print(f"lst 的引用计数: {sys.getrefcount(lst)}")

ref2 = lst
ref3 = lst
print(f"多两个引用后: {sys.getrefcount(lst)}")

del ref2
del ref3
print(f"删除两个引用后: {sys.getrefcount(lst)}")


# ------------------------------------------------------------------------------
# 8. 循环引用与垃圾回收
# ------------------------------------------------------------------------------
print("\n=== 8. 循环引用与 GC ===")
class _Node:
    """内部用一个简单类来制造循环引用（仅用于演示，不属于 OOP 教学）"""
    # 声明 other 属性，否则类型检查器会报"属性 other 未知"
    other: "_Node"


a = _Node()
b = _Node()
a.other = b
b.other = a
# 引用计数为 3：局部变量 a(1) + b.other 指向 a(2) + getrefcount 传参临时 +1(3)
print(f"a 引用计数: {sys.getrefcount(a)}")
# 引用计数为 3：局部变量 b(1) + a.other 指向 b(2) + getrefcount 传参临时 +1(3)
print(f"b 引用计数: {sys.getrefcount(b)}")

# 删除外部引用后，a、b 互相引用，引用计数都不为 0，但已不可达
del a
del b

# 手动触发分代回收，会清理掉这对循环引用
collected = gc.collect()
print(f"本轮 GC 回收了 {collected} 个对象")


# ------------------------------------------------------------------------------
# 9. 弱引用：不增加引用计数
# ------------------------------------------------------------------------------
print("\n=== 9. 弱引用 ===")
class _Data:
    pass


obj = _Data()
ref = weakref.ref(obj)
print(f"弱引用对象还活着吗: {ref() is not None}")  # True
print(f"弱引用不增加计数: {sys.getrefcount(obj)}")

del obj
print(f"删除原对象后，弱引用返回: {ref()}")  # None，对象已被回收


# ------------------------------------------------------------------------------
# 10. 内存占用：sys.getsizeof
# ------------------------------------------------------------------------------
print("\n=== 10. 对象内存占用 ===")
print(f"空列表:   {sys.getsizeof([])} bytes")
print(f"1 个元素: {sys.getsizeof([1])} bytes")
print(f"空字典:   {sys.getsizeof({})} bytes")
print(f"空元组:   {sys.getsizeof(())} bytes")
print(f"int 0:    {sys.getsizeof(0)} bytes")
print(f"int 2**63: {sys.getsizeof(2 ** 63)} bytes")  # 大整数占用更多
print(f"短字符串: {sys.getsizeof('a')} bytes")
print(f"长字符串: {sys.getsizeof('a' * 1000)} bytes")
