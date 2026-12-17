"""
子包里的模块：专门演示相对导入。

本模块的完整名字是 demo_pkg.sub.nested，所以：
    .  = demo_pkg.sub   当前包
    .. = demo_pkg       上一级包

注意：相对导入只能作为"包内模块"使用；直接 python nested.py 运行会报
ImportError: attempted relative import with no known parent package
（因为它不知道自己属于哪个包，.. 无从解析）
"""

from ..text_utils import slugify  # 到上一级包 demo_pkg 里找 text_utils
from ..shapes import Circle, area  # 同一个包里导入另一个模块


def describe():
    """给 main.py 调用的演示函数"""
    c = Circle(1)
    return (
        f"slugify('Hello Python World') = {slugify('Hello Python World')}, "
        f"半径 1 的圆面积 = {area(c):.2f}"
    )