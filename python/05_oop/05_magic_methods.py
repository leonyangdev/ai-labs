# ==============================================================================
# 魔法方法（双下划线方法）：让对象支持运算符、len、print 等内置行为
# ==============================================================================

print("=== 魔法方法 ===")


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