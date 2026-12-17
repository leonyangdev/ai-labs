# ==============================================================================
# 组合（Composition）：对象之间的"有一个"关系
# 与继承的"是一个"相对：继承表达 is-a，组合表达 has-a
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 基础组合
# ------------------------------------------------------------------------------
print("=== 1. 基础组合 ===")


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
# 2. 综合示例：购物车（封装 + 组合 + 方法协作）
# ------------------------------------------------------------------------------
print("\n=== 2. 综合示例：购物车 ===")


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
        if product in self.__items:  # 字典的 in 检查 = 先比 hash，再比 eq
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