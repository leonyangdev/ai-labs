# ==============================================================================
# 推导式：用一行代码从可迭代对象构造容器
# 语法：[表达式 for 变量 in 可迭代对象 if 条件]
# ==============================================================================

# 列表推导式
squares = [x ** 2 for x in range(1, 6)]
print(squares)

# 带条件的列表推导式
evens = [x for x in range(10) if x % 2 == 0]
print(evens)

# 字典推导式
word = "hello"
char_count = {c: word.count(c) for c in word}
print(char_count)