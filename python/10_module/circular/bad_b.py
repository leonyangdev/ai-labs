"""循环导入反例 B：反过来又导入 A，于是形成环。"""

from bad_a import a_func  # ← bad_a 正在初始化，a_func 还不存在


def b_func():
    return "B"