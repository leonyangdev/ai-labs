"""
演示 __name__ 与 if __name__ == "__main__"。

两种用法，__name__ 的值不同：
    python runnable.py     → __name__ == "__main__"，main() 会被执行
    被 main.py import       → __name__ == "runnable"，main() 不会自动执行
"""


def main():
    print(f"  [runnable] main() 里看到的 __name__ = {__name__!r}")


# 模块顶层代码：不管被 import 还是被直接运行，都会执行
print(f"[runnable] 顶层代码总是执行，此时 __name__ = {__name__!r}")

if __name__ == "__main__":
    main()