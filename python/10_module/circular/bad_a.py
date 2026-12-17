"""
循环导入反例 A —— 运行 python bad_a.py 会直接报错。

执行过程：
    1. 开始执行 bad_a.py，执行到 from bad_b import b_func
    2. 转去执行 bad_b.py，它执行 from bad_a import a_func
    3. 而 bad_a 又被当成另一个模块再执行一遍，它又要 bad_b 的 b_func
    4. 此时 bad_b 还是半成品 → ImportError

报错信息形如（具体是哪个名字取决于导入顺序）：
    ImportError: cannot import name 'b_func' from partially initialized
    module 'bad_b' (most likely due to a circular import)

核心原因只有一个：两个模块在顶层互相导入，先加载的那个必然是半成品。
"""

from bad_b import b_func  # ← 罪魁祸首：两个模块在顶层互相导入


def a_func():
    return "A"


if __name__ == "__main__":
    print(a_func())