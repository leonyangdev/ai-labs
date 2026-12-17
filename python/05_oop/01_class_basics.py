# ==============================================================================
# 类与对象基础：定义、实例化、实例属性 vs 类属性、三种方法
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


# 注意：这里叫 Pet 而不是 Dog，避免与后面文件的 Dog 重名（重名会被类型检查器报"遮蔽"）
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
print(f"工厂方法 create_default: {Calculator.create_default()}")