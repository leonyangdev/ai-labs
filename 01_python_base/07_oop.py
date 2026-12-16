
# ==============================================================================
# Python 面向对象编程 OOP
# ==============================================================================


# ------------------------------------------------------------------------------
# 1. 类的定义与实例化
# ------------------------------------------------------------------------------
print("=== 1. 类的定义与实例化 ===")


class Person:
    # 类属性：所有实例共享
    species = "Human"

    def __init__(self, name, age):
        """构造方法，创建对象时自动调用，self 指向当前实例"""
        # 实例属性：每个对象独立拥有
        self.name = name
        self.age = age

    def introduce(self):
        """实例方法，第一个参数 self 必须写，调用时自动传入"""
        print(f"我叫 {self.name}，今年 {self.age} 岁")


p1 = Person("小明", 20)
p2 = Person("小红", 25)

p1.introduce()  # 我叫 小明，今年 20 岁
p2.introduce()

# 直接访问属性
print(f"p1.name = {p1.name}")
print(f"Person.species = {Person.species}")  # 类属性通过类名访问


# ------------------------------------------------------------------------------
# 2. 实例属性 vs 类属性
# ------------------------------------------------------------------------------
print("\n=== 2. 实例属性 vs 类属性 ===")


# 注意：这里叫 Pet 而不是 Dog，避免与第 5 节的 Dog 重名（重名会被类型检查器报"遮蔽"）
class Pet:
    kind = "犬科"  # 类属性

    def __init__(self, name):
        self.name = name  # 实例属性


d1 = Pet("旺财")
d2 = Pet("大黄")
print(f"d1.kind={d1.kind}, d2.kind={d2.kind}")  # 共享同一个类属性

# 修改类属性，所有实例都受影响
Pet.kind = "犬科动物"
print(f"修改类属性后: d1.kind={d1.kind}, d2.kind={d2.kind}")

# 如果用实例给同名属性赋值，会在实例上创建一个同名属性，屏蔽类属性
d1.kind = "中华田园犬"
print(f"d1.kind={d1.kind}, d2.kind={d2.kind}, Pet.kind={Pet.kind}")


# ------------------------------------------------------------------------------
# 3. 实例方法 / 类方法 / 静态方法
# ------------------------------------------------------------------------------
print("\n=== 3. 实例方法 / 类方法 / 静态方法 ===")


class Calculator:
    brand = "Casio"  # 类属性

    def add(self, a, b):
        """实例方法：能访问实例和类"""
        return a + b

    @classmethod
    def get_brand(cls):
        """类方法：第一个参数是 cls（类本身），能访问类属性"""
        return cls.brand

    @classmethod
    def create_default(cls):
        """工厂方法：返回一个实例"""
        return cls()

    @staticmethod
    def is_even(n):
        """静态方法：不依赖实例或类，就是一个放在类里的普通函数"""
        return n % 2 == 0


calc = Calculator()
print(f"实例方法 add: {calc.add(3, 5)}")
print(f"类方法 get_brand: {Calculator.get_brand()}")
print(f"静态方法 is_even(4): {Calculator.is_even(4)}")


# ------------------------------------------------------------------------------
# 4. 封装：私有属性 + @property
# ------------------------------------------------------------------------------
print("\n=== 4. 封装 ===")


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


# 带 setter 的 property，可做校验
print("\n=== property 带 setter ===")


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


# ------------------------------------------------------------------------------
# 5. 继承与方法重写
# ------------------------------------------------------------------------------
print("\n=== 5. 继承 ===")


class Animal:
    def __init__(self, name):
        self.name = name

    def speak(self):
        return f"{self.name} 发出了声音"

    def info(self):
        return f"这是一只 {self.__class__.__name__}，名字叫 {self.name}"


class Cat(Animal):
    def speak(self):  # 方法重写（override）
        return f"{self.name}：喵~"


class Dog(Animal):
    def __init__(self, name, breed):
        # super() 调用父类的 __init__，避免重复代码
        super().__init__(name)
        self.breed = breed

    def speak(self):
        return f"{self.name}：汪！"

    def info(self):
        # super().info() 调用父类被重写的方法
        return f"{super().info()}，品种是 {self.breed}"


cat = Cat("咪咪")
dog = Dog("旺财", "柴犬")
print(cat.speak())
print(dog.speak())
print(dog.info())

# isinstance 判断对象是否是某类（或其子类）的实例
print(f"dog 是 Animal? {isinstance(dog, Animal)}")
print(f"dog 是 Dog? {isinstance(dog, Dog)}")
print(f"Dog 是 Animal 的子类? {issubclass(Dog, Animal)}")


# ------------------------------------------------------------------------------
# 6. 多态
# ------------------------------------------------------------------------------
print("\n=== 6. 多态 ===")

animals = [Cat("小白"), Dog("小黑", "拉布拉多"), Animal("未知")]
for animal in animals:
    # 同一个方法调用，不同子类表现出不同行为
    print(animal.speak())


# 鸭子类型：不关心类型，只关心有没有对应的方法
def make_sound(obj):
    return obj.speak()


class Duck:
    def speak(self):
        return "嘎嘎嘎"


print(make_sound(Duck()))  # 只要有 speak 方法就能用


# ------------------------------------------------------------------------------
# 7. 多继承与 MRO
# ------------------------------------------------------------------------------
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
print("\n=== 7. 多继承与 MRO ===")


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


# ------------------------------------------------------------------------------
# 8. 魔法方法（双下划线方法）
# ------------------------------------------------------------------------------
print("\n=== 8. 魔法方法 ===")


class Vector:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        """给开发者看的字符串表示，在交互式/调试时显示"""
        return f"Vector({self.x}, {self.y})"

    def __str__(self):
        """给用户看的字符串表示，print 时调用"""
        return f"({self.x}, {self.y})"

    def __add__(self, other):
        """支持 + 运算符"""
        return Vector(self.x + other.x, self.y + other.y)

    def __eq__(self, other):
        """支持 == 比较"""
        return self.x == other.x and self.y == other.y

    def __len__(self):
        """支持 len()，这里返回向量的维度"""
        return 2

    def __call__(self, scalar):
        """让实例可以像函数一样被调用，返回缩放后的向量"""
        return Vector(self.x * scalar, self.y * scalar)


v1 = Vector(1, 2)
v2 = Vector(3, 4)
print(f"repr: {repr(v1)}")
print(f"str:  {v1}")
print(f"v1 + v2 = {v1 + v2}")
print(f"v1 == Vector(1,2): {v1 == Vector(1, 2)}")
print(f"len(v1) = {len(v1)}")
print(f"v1(3) = {v1(3)}")  # 调用 __call__


# ------------------------------------------------------------------------------
# 9. 组合（Composition）：对象之间的"有一个"关系
# ------------------------------------------------------------------------------
print("\n=== 9. 组合 ===")


class Engine:
    def start(self):
        return "引擎启动"


class Wheel:
    def __init__(self, brand):
        self.brand = brand

    def roll(self):
        return f"{self.brand} 轮胎滚动"


class Car:
    """Car 由 Engine 和多个 Wheel 组合而成"""

    def __init__(self, wheel_brand):
        self.engine = Engine()  # 组合：Car 有一个 Engine
        self.wheels = [Wheel(wheel_brand) for _ in range(4)]  # 组合：Car 有四个 Wheel

    def drive(self):
        return f"{self.engine.start()}，{self.wheels[0].roll()}"


car = Car("米其林")
print(car.drive())


# ------------------------------------------------------------------------------
# 10. 综合示例：购物车（封装 + 组合 + 方法协作）
# ------------------------------------------------------------------------------
print("\n=== 10. 综合示例：购物车 ===")


class Product:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __repr__(self):
        return f"Product({self.name}, {self.price})"


class ShoppingCart:
    def __init__(self):
        # 用字典存 {商品: 数量}，外部不可直接访问，只能通过方法操作
        self.__items = {}

    def add(self, product, quantity=1):
        self.__items[product] = self.__items.get(product, 0) + quantity

    def remove(self, product):
        if product in self.__items: # 字典的 in 检查 = 先比 hash，再比 eq
            del self.__items[product]

    @property
    def total(self):
        return sum(p.price * q for p, q in self.__items.items())

    @property
    def count(self):
        return sum(self.__items.values())

    def receipt(self):
        lines = ["=== 购物清单 ==="]
        for product, qty in self.__items.items():
            lines.append(f"{product.name} x{qty} = {product.price * qty}")
        lines.append(f"共 {self.count} 件，合计 {self.total} 元")
        return "\n".join(lines)


cart = ShoppingCart()
cart.add(Product("苹果", 5), 3)
cart.add(Product("牛奶", 12), 2)
cart.add(Product("面包", 8))
cart.remove(Product("面包", 8))  # 注意：Product 需要 __eq__ 才能匹配到，这里演示下
print(cart.receipt())

# 因为 Product 没实现 __eq__，上面 remove 没匹配到。补一个带 __eq__ 的版本：
print("\n--- 给 Product 加上 __eq__ 后 ---")


class ProductV2:
    def __init__(self, name, price):
        self.name = name
        self.price = price

    def __eq__(self, other):
        return isinstance(other, ProductV2) and self.name == other.name and self.price == other.price

    def __hash__(self):
        return hash((self.name, self.price))


cart2 = ShoppingCart()
p_apple = ProductV2("苹果", 5)
cart2.add(p_apple, 3)
cart2.add(ProductV2("牛奶", 12), 2)
cart2.remove(ProductV2("苹果", 5))  # 现在能匹配到了
print(cart2.receipt())
