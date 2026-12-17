# ==============================================================================
# 继承与多态：方法重写、super()、鸭子类型
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. 继承与方法重写
# ------------------------------------------------------------------------------
print("=== 1. 继承 ===")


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
# 2. 多态：同一个方法调用，不同子类表现出不同行为
# ------------------------------------------------------------------------------
print("\n=== 2. 多态 ===")

animals = [Cat("小白"), Dog("小黑", "拉布拉多"), Animal("未知")]
for animal in animals:
    print(animal.speak())


# 鸭子类型：不关心类型，只关心有没有对应的方法
def make_sound(obj):
    return obj.speak()


class Duck:
    def speak(self):
        return "嘎嘎嘎"


print(make_sound(Duck()))  # 只要有 speak 方法就能用