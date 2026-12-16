# 1.数值类型
age = 18
temperature = 36.5
complex_data = 3 + 4j
is_right = False

print(type(age)) # <class 'int'> 整数类型
print(type(temperature)) # <class 'float'> 浮点数类型
print(type(complex_data)) # <class 'complex'> 复数类型
print(type(is_right)) # <class 'bool'> 布尔类型，bool 是 int 的子类

print(isinstance(is_right, bool)) # True
print(isinstance(is_right, int)) # True, 因为 bool 是 int 的子类


# 2.字符串类型
model = "qwen"
query = "什么是 RAG？"
prompt = f"""
你是一个人工智能助手。

当前模型：{model}
用户问题：{query}

请准确回答用户的问题。
"""
print(type(model)) # <class 'str'>
print(prompt) # 你是一个人工智能助手。\n\n当前模型：qwen\n用户问题：什么是 RAG？\n\n请准确回答用户的问题。

# 3. bool 类型
stream = True
print(type(stream)) # <class 'bool'>

# 4. None 类型
result = None
print(type(result)) # <class 'NoneType'>


"""
=========================================
数据类型转换

1. int() 函数用于将其他数据类型转换为整数类型。
2. float() 函数用于将其他数据类型转换为浮点数类型。
3. complex() 函数用于将其他数据类型转换为复数类型。
4. str() 函数用于将其他数据类型转换为字符串类型。
5. bool() 函数用于将其他数据类型转换为布尔类型。
6. NoneType() 函数用于将其他数据类型转换为 None 类型。
"""

print(int("123")) # 123
print(int(123.45)) # 123
print(float("123.45")) # 123.45
print(float(100)) # 100.0

print(complex("1+2j")) # (1+2j)

print(str(123)) # "123"

print(bool(123)) # True
print(bool("False")) # True

print(bool(None)) # False
print(bool({})) # False
print(bool(0)) # False
print(bool("")) # False
print(bool([])) # False

test = 1.1 + 2
print(type(test))


"""
字符串 相关 api
"""

text = "  Hello Python  "
print(text.strip())
print(text.lower())
print(text.upper())
print(text.replace("Python", "AI"))
print(text.startswith("Hello"))
print(text.endswith("Python"))
print(text.split(" "))


text2 = "Hello Python"

print(text2[0])      # H
print(text2[0:5])    # Hello
print(text2[:5])     # Hello
print(text2[-6:])    # Python
print(text2[::-1])   # 反转字符串


