# ==============================================================================
# 拷贝与内存回收：浅拷贝 / 深拷贝 / 引用计数 / GC / 弱引用
# 承接 03_object_reference.py：理解了"变量是标签"，再来看对象是怎么被复制和回收的
# ==============================================================================

import copy
import gc
import sys
import weakref

# ------------------------------------------------------------------------------
# 1. 浅拷贝 vs 深拷贝
# ------------------------------------------------------------------------------
print("=== 1. 浅拷贝 vs 深拷贝 ===")
original = [[1, 2], [3, 4], {"a": 1}]

# 浅拷贝：只拷贝最外层，内层元素仍是引用
shallow = copy.copy(original)
# 也可写成 original.copy()、original[:]、list(original)

shallow[0].append(99)  # 改内层对象
print(f"original: {original}")  # original 也变了！因为内层是共享引用
print(f"shallow:  {shallow}")

# 深拷贝：递归拷贝所有层级
original2 = [[1, 2], [3, 4]]
deep = copy.deepcopy(original2)
deep[0].append(99)
print(f"original2: {original2}")  # 不受影响
print(f"deep:      {deep}")


# ------------------------------------------------------------------------------
# 2. 引用计数
# ------------------------------------------------------------------------------
print("\n=== 2. 引用计数 ===")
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
# 3. 循环引用与垃圾回收
# ------------------------------------------------------------------------------
print("\n=== 3. 循环引用与 GC ===")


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
# 4. 弱引用：不增加引用计数
# ------------------------------------------------------------------------------
print("\n=== 4. 弱引用 ===")


class _Data:
    pass


obj = _Data()
ref = weakref.ref(obj)
print(f"弱引用对象还活着吗: {ref() is not None}")  # True
print(f"弱引用不增加计数: {sys.getrefcount(obj)}")

del obj
print(f"删除原对象后，弱引用返回: {ref()}")  # None，对象已被回收


# ------------------------------------------------------------------------------
# 5. 内存占用：sys.getsizeof
# ------------------------------------------------------------------------------
print("\n=== 5. 对象内存占用 ===")
print(f"空列表:   {sys.getsizeof([])} bytes")
print(f"1 个元素: {sys.getsizeof([1])} bytes")
print(f"空字典:   {sys.getsizeof({})} bytes")
print(f"空元组:   {sys.getsizeof(())} bytes")
print(f"int 0:    {sys.getsizeof(0)} bytes")
print(f"int 2**63: {sys.getsizeof(2 ** 63)} bytes")  # 大整数占用更多
print(f"短字符串: {sys.getsizeof('a')} bytes")
print(f"长字符串: {sys.getsizeof('a' * 1000)} bytes")