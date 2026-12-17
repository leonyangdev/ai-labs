# ==============================================================================
# 常用内置函数速查
# range / enumerate / zip 的迭代用法见 03_control_flow/03_iteration.py
# ==============================================================================

# len()：获取长度
print(len("Python"))  # 6
print(len([1, 2, 3]))  # 3

# abs()：绝对值
print(abs(-42))  # 42

# round()：四舍五入，第二个参数是保留的小数位
print(round(3.14159, 2))  # 3.14

# isinstance() / type()：类型判断
print(isinstance(42, int))        # True
print(isinstance("hello", str))   # True
print(type(3.14))                 # <class 'float'>

# all() / any()：批量判断条件
print(all([True, True, False]))   # False（全部为 True 才返回 True）
print(any([True, False, False]))  # True（任一为 True 就返回 True）

# 空集合上的边界情况：all 返回 True，any 返回 False
print(all([]), any([]))