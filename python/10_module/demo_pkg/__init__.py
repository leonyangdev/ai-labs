"""
demo_pkg —— 一个最小的"包"示例。

包 = 带 __init__.py 的目录。第一次 import 这个包（或包里的任何模块）时，
__init__.py 会被从头到尾执行一次，执行完整个包就进了 sys.modules 缓存，
之后再 import 直接拿缓存，不会重复执行。
"""

# 包级元信息（约定俗成，不是语法要求）
__version__ = "1.0.0"

# 初始化代码：把子模块里的成员"提"到包这一层
# 这样调用方写 demo_pkg.area(...) 就行，不用写 demo_pkg.shapes.area(...)
from .shapes import area, Circle
from .text_utils import slugify

print(f"[demo_pkg] __init__.py 执行了，__name__ = {__name__!r}")

# 声明对外 API：决定 from demo_pkg import * 会拿到什么
__all__ = ["area", "Circle", "slugify", "__version__"]