# ==============================================================================
# 作用域与闭包：local / global、nonlocal、函数工厂
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 变量作用域（局部 vs 全局）
# ------------------------------------------------------------------------------
print("=== 1. 作用域 ===")
global_var = "我是全局变量"


def scope_demo():
    local_var = "我是局部变量"
    print(local_var)
    print(global_var)  # 可以读取全局变量


scope_demo()
print(global_var)
# print(local_var)  # 报错: local_var 未定义


# 使用 global 关键字在函数内修改全局变量
count = 0


def increment():
    global count
    count += 1


increment()
increment()
print(count)  # 2


# ------------------------------------------------------------------------------
# 2. 闭包：函数内部返回函数，并记住外部变量
# ------------------------------------------------------------------------------
print("\n=== 2. 闭包 ===")


def make_counter():
    """返回一个计数器函数，每次调用加 1"""
    count = 0

    def counter():
        nonlocal count  # 修改外层函数的局部变量
        count += 1
        return count

    return counter


counter_a = make_counter()
counter_b = make_counter()
print(counter_a())  # 1
print(counter_a())  # 2
print(counter_b())  # 1（各自独立的状态）


# 闭包的另一个常见形态：函数工厂
def make_multiplier(n):
    """返回一个乘以 n 的函数"""
    return lambda x: x * n


double = make_multiplier(2)
triple = make_multiplier(3)
print(double(10), triple(10))  # 20 30