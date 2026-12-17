# ==============================================================================
# Python 模块化（Module / Package / Import）
# 一句话理解：模块化 = 把代码拆成"一个文件一个文件"的小单元，用 import 拼起来，
#            让每个文件只干一件事，同时把"对外接口"和"内部细节"分开。
#
# 本目录结构：
#
#   13_module/
#   ├── main.py              ← 你现在看的这个，讲解用
#   ├── runnable.py          ← 演示 __name__ == "__main__"
#   ├── demo_pkg/            ← 一个"包"（目录 + __init__.py）
#   │   ├── __init__.py      ← 包的入口：初始化代码 + 对外导出
#   │   ├── shapes.py        ← 普通模块
#   │   ├── text_utils.py    ← 普通模块
#   │   └── sub/             ← 子包：包里面还能套包
#   │       ├── __init__.py
#   │       └── nested.py    ← 演示相对导入
#   └── circular/            ← 演示循环导入
#       ├── bad_a.py / bad_b.py     ← 反例（运行会报错）
#       └── good_a.py / good_b.py   ← 正解（延迟导入）
#
# 运行方式：进入本目录执行  python main.py
# ==============================================================================

import os
import subprocess
import sys
import tempfile

BASE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------------------
# 1. 什么是模块：一个 .py 文件就是一个模块
# ------------------------------------------------------------------------------
# 模块（module） = 一个 .py 文件，文件名（去掉 .py）就是模块名
# 包（package）   = 一个目录，里面有 __init__.py，目录里可以放模块和子包
# 库（library）   = 一组打包发布出去给别人用的包，比如 requests、numpy
#
# import 一个模块时，Python 会做三件事：
#   ① 找到对应的 .py 文件  ② 从头到尾执行一遍  ③ 把结果缓存进 sys.modules
print("=== 1. 什么是模块 ===")

import demo_pkg  # ← 这一行会触发 demo_pkg/__init__.py 被执行一次

print(f"模块名 __name__   : {demo_pkg.__name__!r}")
print(f"文件位置 __file__ : {demo_pkg.__file__}")
print(f"模块文档 __doc__  : {demo_pkg.__doc__.strip().splitlines()[0]!r}")
print(f"模块里的公开名字  : {[n for n in dir(demo_pkg) if not n.startswith('_')]}")


# ------------------------------------------------------------------------------
# 2. 导入的五种写法
# ------------------------------------------------------------------------------
print("\n=== 2. 导入的五种写法 ===")

# ① import 模块名：拿到模块对象，用"模块名.成员"访问
import demo_pkg.shapes

print(f"① import demo_pkg.shapes        -> {demo_pkg.shapes.Circle(1)}")

# ② from 模块 import 成员：只拿需要的名字，调用时不用写模块前缀
from demo_pkg.shapes import area

print(f"② from ... import area          -> {area(demo_pkg.shapes.Circle(2)):.2f}")

# ③ as 起别名：名字太长、或者和本地变量冲突时用
from demo_pkg.text_utils import slugify as to_slug

print(f"③ slugify 起别名                -> {to_slug('Hello Python World')}")

# ④ import a.b.c：左边的包名会被绑定到当前作用域
import demo_pkg.sub.nested as nested

print(f"④ import 子包里的模块           -> {nested.__name__}")

# ⑤ from 包 import 子模块：不用写到完整路径
from demo_pkg.sub import nested as nested2

print(f"⑤ from 包 import 子模块         -> {nested2 is nested}")

# 注意：写在函数内部的 import 也合法（叫延迟导入），第 9 节会用它解决循环导入


# ------------------------------------------------------------------------------
# 3. 模块只会被执行一次：sys.modules 缓存
# ------------------------------------------------------------------------------
print("\n=== 3. 模块只会被执行一次：sys.modules 缓存 ===")
# 上面第 1 节 import 时打印过一次 [demo_pkg]，这里再 import 一次，不会再打印
import demo_pkg as demo_pkg_again

print(f"'demo_pkg' 已经在 sys.modules 里: {'demo_pkg' in sys.modules}")
print(f"两次 import 拿到的是同一个对象  : {demo_pkg_again is demo_pkg}")
print(f"当前已加载的 demo_pkg 系模块    : {sorted(m for m in sys.modules if m.startswith('demo_pkg'))}")


# ------------------------------------------------------------------------------
# 4. 包：目录 + __init__.py
# ------------------------------------------------------------------------------
# __init__.py 的三个作用：
#   ① 标记这是一个包（Python 3.3+ 不加也能当"命名空间包"用，但建议保留）
#   ② 放包的初始化代码（只执行一次）
#   ③ 把子模块的成员"提"到包这一层，对外只暴露想要的 API
print("\n=== 4. 包：目录 + __init__.py ===")

print(f"demo_pkg.__version__ = {demo_pkg.__version__!r}          # __init__.py 里定义的包级属性")
print(f"demo_pkg.area(...)   = {demo_pkg.area(demo_pkg.Circle(3)):.2f}   # 包级导出，不用写 demo_pkg.shapes.area")
print(f"demo_pkg.__path__    = {list(demo_pkg.__path__)}")
print(f"普通模块有 __path__ 吗: {hasattr(demo_pkg.shapes, '__path__')}   # 只有包才有")


# ------------------------------------------------------------------------------
# 5. __all__ 与 from ... import *
# ------------------------------------------------------------------------------
# 星号导入会把对方模块里的名字全部灌进当前作用域，容易撞名字，一般不推荐。
# 如果对方定义了 __all__，星号导入就只导入 __all__ 里列出的名字。
print("\n=== 5. __all__ 与 from ... import * ===")

print(f"demo_pkg.__all__ = {demo_pkg.__all__}")

# 星号导入只能写在模块顶层，这里用 exec 执行，只是为了不打乱讲解顺序
ns = {}
exec("from demo_pkg import *", ns)
print(f"星号导入拿到的名字: {sorted(k for k in ns if k != '__builtins__')}")
print("→ 因为 __init__.py 声明了 __all__，所以 shapes / text_utils 这些子模块名不会被导入")
print("→ 没有 __all__ 时，星号导入会带走所有不以 _ 开头的名字（包括子模块名）")


# ------------------------------------------------------------------------------
# 6. 绝对导入 vs 相对导入
# ------------------------------------------------------------------------------
# 绝对导入：from demo_pkg.text_utils import slugify —— 从根包写起，推荐
# 相对导入：from ..text_utils import slugify        —— 只在包内部用
#             .  = 当前包    .. = 上一级包    ... = 再上一级
print("\n=== 6. 绝对导入 vs 相对导入 ===")
print("nested.py 里用的是相对导入：")
print("  from ..text_utils import slugify   # .. = demo_pkg")
print("  from ..shapes import Circle, area")
print(f"调用结果: {nested.describe()}")
print("相对导入的限制：必须作为『包内模块』运行；直接 python nested.py 会报")
print("  ImportError: attempted relative import with no known parent package")


# ------------------------------------------------------------------------------
# 7. __name__ 与 if __name__ == "__main__"
# ------------------------------------------------------------------------------
# 模块被 import 时，__name__ 是模块名；被直接运行时，__name__ 是 "__main__"
# 所以 if __name__ == "__main__" 用来区分"当脚本跑"和"被别人导入"两种情况
print("\n=== 7. __name__ 与 if __name__ == '__main__' ===")

import runnable

print(f"被 import 时 runnable.__name__ = {runnable.__name__!r}，所以 main() 没有被自动调用")
print("手动调用 runnable.main():")
runnable.main()

print("\n直接运行 python runnable.py（开子进程，隔离输出）:")
r = subprocess.run([sys.executable, "runnable.py"], cwd=BASE, capture_output=True, text=True)
print(r.stdout.rstrip())

print("\n用 -m 运行包里的模块：python -m demo_pkg.shapes")
print("（-m 会把目标模块的 __name__ 设成 '__main__'，同时仍会先执行父包的 __init__.py）")
r = subprocess.run([sys.executable, "-m", "demo_pkg.shapes"], cwd=BASE, capture_output=True, text=True)
print(r.stdout.rstrip())


# ------------------------------------------------------------------------------
# 8. 模块搜索路径与同名遮蔽
# ------------------------------------------------------------------------------
# import 时的查找顺序：内置模块 → sys.path 里依次找，找到第一个就停
print("\n=== 8. 模块搜索路径与同名遮蔽 ===")
print("sys.path 的内容（越靠前优先级越高）：")
for i, p in enumerate(sys.path):
    print(f"  [{i}] {p or '(空字符串 = 当前工作目录)'}")

print("\n演示遮蔽：临时目录里放一个 random.py，再 import random")
with tempfile.TemporaryDirectory() as tmpdir:
    with open(os.path.join(tmpdir, "random.py"), "w", encoding="utf-8") as f:
        f.write("WHO = '你自己的 random.py'\n")
    with open(os.path.join(tmpdir, "shadow.py"), "w", encoding="utf-8") as f:
        f.write(
            "import random\n"
            "print('拿到的是:', random.__file__)\n"
            "print('内容    :', getattr(random, 'WHO', '标准库的 random 没有 WHO 属性'))\n"
        )
    r = subprocess.run([sys.executable, "shadow.py"], cwd=tmpdir, capture_output=True, text=True)
    print(r.stdout.rstrip())

print("→ 脚本所在目录排在 sys.path[0]，所以自己的 random.py 把标准库遮蔽了")
print("→ 起名时避开 random.py / json.py / email.py / typing.py 这类标准库名字")


# ------------------------------------------------------------------------------
# 9. 循环导入（circular import）
# ------------------------------------------------------------------------------
# a 导入 b，b 又导入 a：先被加载的那个模块还没执行完，对方就要它的成员 → 报错
print("\n=== 9. 循环导入 ===")
circular_dir = os.path.join(BASE, "circular")

print("反例：bad_a.py 顶层 from bad_b import b_func，bad_b.py 顶层 from bad_a import a_func")
r = subprocess.run([sys.executable, "bad_a.py"], cwd=circular_dir, capture_output=True, text=True)
print(f"返回码: {r.returncode}")
err = [ln for ln in r.stderr.splitlines() if ln.startswith("ImportError")]
print(f"报错   : {err[0].rsplit(' (', 1)[0]}")  # 去掉末尾的文件路径，只留错误本身

print("\n正解一：把 import 推迟到函数内部（用到时才导入）")
r = subprocess.run([sys.executable, "good_a.py"], cwd=circular_dir, capture_output=True, text=True)
print(f"返回码: {r.returncode}")
print(f"输出   : {r.stdout.strip()}")
print("正解二：把双方都依赖的那部分抽到第三个模块，让依赖变成单向")


# ------------------------------------------------------------------------------
# 10. 小结
# ------------------------------------------------------------------------------
print("\n=== 10. 小结：当前目录结构 ===")
for root, dirs, files in os.walk(BASE):
    dirs[:] = sorted(d for d in dirs if d != "__pycache__")
    depth = root[len(BASE):].count(os.sep)
    print("    " * depth + os.path.basename(root) + "/")
    for name in sorted(files):
        print("    " * (depth + 1) + name)

print("""
模块化记住三条就够了：
  1. 一个文件一个模块；目录 + __init__.py 就是包；包还能套子包。
  2. 对外只暴露想暴露的：__all__ 声明公开 API，下划线开头的是内部实现。
  3. 依赖保持单向：a 导入 b，就别让 b 再导入 a；必须互相调用时用延迟导入或抽公共模块。
""")