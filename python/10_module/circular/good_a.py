"""
循环导入正解：把 import 推迟到函数内部（用到时才导入）。

顶层只定义函数，不导入 bad_b 的对端，所以加载 good_a 时不会触发对方；
等真正调用 a_func 时，good_b 已经能被完整加载，环就断开了。
"""


def a_func():
    from good_b import b_func  # 延迟导入：调用时才加载

    return "A -> " + b_func()


if __name__ == "__main__":
    print(a_func())