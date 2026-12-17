"""
good_a 的伙伴模块：这里顶层导入 good_a 没问题，
因为 good_a 的顶层并没有回头导入 good_b，依赖方向是单向的。
"""

from good_a import a_func


def b_func():
    return "B"


def call_a():
    return a_func() + "（B 也能反过来用 A，因为导入发生在函数内部）"