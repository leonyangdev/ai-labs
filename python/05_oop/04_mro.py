# ==============================================================================
# 多继承与 MRO（方法解析顺序）
#
# 本节演示一个经典的"钻石继承"结构：
#
#        A
#       / \
#      B   C
#       \ /
#        D
#
# B 和 C 都继承自 A，D 同时继承 B 和 C。
# 问题：当调用 d.hello() 时，A.hello 会被调用几次？
# 直觉上 B、C 各自调一次 super() 都会到 A，好像会调用两次，
# 但 Python 用 MRO 保证 A 只被调用一次 —— 这正是本节要讲的核心。
# ==============================================================================

print("=== 多继承与 MRO ===")


# A 是钻石结构的顶端（公共祖先），没有父类（默认继承 object）
class A:
    def hello(self):
        print("A.hello")


# B 继承 A，重写 hello：先打印自己，再用 super() 把调用传给链上的下一个
class B(A):
    def hello(self):
        print("B.hello")
        # super() 不是"调用父类 A"，而是"在 self 的 MRO 链里找 B 的下一个"
        # 当 self 是 D 的实例时，MRO 是 D→B→C→A→object，B 的下一个是 C
        super().hello()


# C 同样继承 A，结构和 B 对称
class C(A):
    def hello(self):
        print("C.hello")
        # 当 self 是 D 的实例时，C 在 MRO 里的下一个是 A
        super().hello()


# D 同时继承 B 和 C（多继承），括号里的顺序决定 MRO 的优先级
class D(B, C):
    def hello(self):
        print("D.hello")
        # D 在 MRO 里的下一个是 B
        super().hello()


d = D()
# 实际调用链（函数套函数，逐层深入再返回）：
#   d.hello() → D.hello → super() → B.hello → super() → C.hello → super() → A.hello → 结束
# 打印顺序：D.hello → B.hello → C.hello → A.hello
# A 只打印一次，因为整条 MRO 链是一条直线，A 在链中只占一个位置
d.hello()

# MRO（方法解析顺序）：D -> B -> C -> A -> object
# __mro__ 是一个元组，列出 Python 查找方法时依次检查的类，每个类只出现一次
# C3 线性化算法保证：①每个类只出现一次 ②子类在父类前面 ③声明顺序被尊重
print(f"D 的 MRO: {[c.__name__ for c in D.__mro__]}")