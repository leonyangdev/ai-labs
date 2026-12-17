# ==============================================================================
# 封装：私有属性 + @property 受控访问
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 双下划线 = 名称改写（name mangling）
# ------------------------------------------------------------------------------
print("=== 1. 私有属性 ===")


class BankAccount:
    def __init__(self, owner, balance=0):
        self.owner = owner
        # 双下划线开头 = 名称改写（name mangling），外部不能直接访问
        self.__balance = balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("金额必须为正")
        self.__balance += amount

    def withdraw(self, amount):
        if amount > self.__balance:
            raise ValueError("余额不足")
        self.__balance -= amount

    # @property 把方法变成属性访问方式，实现只读/受控写入
    @property
    def balance(self):
        return self.__balance


acc = BankAccount("小明", 100)
acc.deposit(50)
# acc.__balance  # 报错：AttributeError，外部无法直接访问
print(f"通过 property 读取余额: {acc.balance}")
# acc.balance = 999  # 报错：不能直接赋值（没有 setter）


# ------------------------------------------------------------------------------
# 2. 带 setter / deleter 的 property：可做校验和清理
# ------------------------------------------------------------------------------
print("\n=== 2. property 带 setter ===")


class Temperature:
    def __init__(self, celsius=0):
        self.celsius = celsius

    @property
    def celsius(self):
        return self._celsius

    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("温度不能低于绝对零度")
        self._celsius = value

    @celsius.deleter
    def celsius(self):
        """对应 del t.celsius，在这里做清理工作"""
        print("[deleter] 正在清除温度数据...")
        # 注意：这里不能 del self.celsius，否则会递归调用自己！
        # 要直接操作底层存储字段 _celsius
        if hasattr(self, "_celsius"):
            del self._celsius

    @property
    def fahrenheit(self):
        """只读属性：由 celsius 计算得出"""
        return self.celsius * 9 / 5 + 32


t = Temperature(25)
print(f"摄氏: {t.celsius}, 华氏: {t.fahrenheit}")
t.celsius = 100  # 走 setter，会校验
print(f"修改后摄氏: {t.celsius}")
# t.fahrenheit = 200  # 报错：没有 setter，只读

# del t.celsius 触发 deleter
print(f"删除前实例字典: {t.__dict__}")
del t.celsius
print(f"删除后实例字典: {t.__dict__}")
try:
    t.celsius  # 数据已被 deleter 清掉，再读会因为 _celsius 不存在而报错
except AttributeError as e:
    print(f"读取报错: {e}")

# fahrenheit 是只读 property，没有 deleter，del 会报错
try:
    del t.fahrenheit
except AttributeError as e:
    print(f"del 只读属性报错: {e}")