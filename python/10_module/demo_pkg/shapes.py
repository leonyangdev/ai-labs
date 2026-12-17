"""
几何形状模块：演示一个最普通的模块长什么样。

两种运行方式：
    python demo_pkg/shapes.py     可行，因为本文件没有用相对导入
    python -m demo_pkg.shapes     推荐，以"包内模块"的方式运行
"""

# 模块级常量：跟着模块一起加载，全模块共享
PI = 3.14159


class Circle:
    """圆：半径 + 面积计算"""

    def __init__(self, radius):
        self.radius = radius

    def __repr__(self):
        return f"Circle(radius={self.radius})"


def area(shape):
    """计算圆的面积"""
    return PI * shape.radius ** 2


def _internal():
    """下划线开头 = 内部实现，别从外部调用（约定，不是强制）"""
    return "内部细节，不承诺对外稳定"


def main():
    print(f"半径 2 的圆面积: {area(Circle(2)):.2f}")


# 既可以被 import（此时 __name__ 是 "demo_pkg.shapes"，不会执行 main），
# 也可以被直接运行（此时 __name__ 是 "__main__"，执行 main）
if __name__ == "__main__":
    main()