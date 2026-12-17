# ==============================================================================
# os.path 与 __file__：路径到底是怎么算出来的
#
# 这行代码几乎是每个项目都会写一次：
#     BASE = os.path.dirname(os.path.abspath(__file__))
#
# 它解决的问题：不管用户在哪个目录下执行 python，都能稳定拿到"本脚本所在目录"，
# 从而拼出同级的配置、数据、子模块路径。
# ==============================================================================

import os
import shutil
import tempfile

# ------------------------------------------------------------------------------
# 1. 拆开看：三个函数各自干了什么
# ------------------------------------------------------------------------------
print("=== 1. 逐个拆解 ===")

print(f"__file__                  = {__file__}")
# __file__ 是"当前模块的文件路径"，但它可能是相对路径（取决于启动方式）

print(f"os.path.abspath(__file__) = {os.path.abspath(__file__)}")
# abspath：把相对路径转成绝对路径（基于当前工作目录 cwd 解析 . 和 ..）

BASE = os.path.dirname(os.path.abspath(__file__))
print(f"os.path.dirname(...)      = {BASE}")
# dirname：纯粹的字符串切分，去掉最后一段，得到"所在目录"

print(f"os.getcwd()               = {os.getcwd()}")
# cwd 是"进程的当前工作目录"，和脚本放在哪没有必然关系


# ------------------------------------------------------------------------------
# 2. 为什么要先 abspath 再 dirname
# ------------------------------------------------------------------------------
print("\n=== 2. 顺序为什么不能反 ===")
print("  如果直接 dirname(__file__)：")
print(f"    os.path.dirname(__file__) = {os.path.dirname(__file__)}")
print("  当程序从别的目录启动、__file__ 是相对路径时，dirname 也只会返回相对目录，")
print("  之后 os.path.join 出来的路径仍然依赖 cwd，换个目录运行就崩。")
print("  先 abspath 拿到绝对路径，dirname 得到的目录才是稳定可用的。")


# ------------------------------------------------------------------------------
# 3. 常用组合：拼同级文件、判断存在、取扩展名
# ------------------------------------------------------------------------------
print("\n=== 3. 常用组合 ===")
sibling = os.path.join(BASE, "01_file_io.py")  # 永远用 join 拼接，别手写 '/'
print(f"同级文件路径: {sibling}")
print(f"是否存在    : {os.path.exists(sibling)}")
print(f"是文件吗    : {os.path.isfile(sibling)}")
print(f"是目录吗    : {os.path.isdir(BASE)}")
print(f"文件名      : {os.path.basename(__file__)}")
print(f"扩展名      : {os.path.splitext(__file__)[1]}")
print(f"上一级目录  : {os.path.dirname(BASE)}")
print(f"相对到 BASE : {os.path.relpath(sibling, BASE)}")


# ------------------------------------------------------------------------------
# 4. cwd 与脚本目录不是一回事（这是最常见的踩坑点）
# ------------------------------------------------------------------------------
print("\n=== 4. cwd vs 脚本目录 ===")
print("  相对路径永远相对 cwd 解析，所以 os.chdir 之后一切相对路径都变了")

old_cwd = os.getcwd()
tmp = tempfile.mkdtemp(prefix="py_cwd_")
os.chdir(tmp)
print(f"  切到临时目录后 cwd: {os.getcwd()}")
print(f"  '相对文件.txt' 现在指向: {os.path.abspath('相对文件.txt')}")
os.chdir(old_cwd)
print(f"  切回来后 BASE 仍然稳定: {BASE}")


# ------------------------------------------------------------------------------
# 5. 目录创建与遍历
# ------------------------------------------------------------------------------
print("\n=== 5. 目录操作 ===")
target = os.path.join(tmp, "a", "b", "c")
os.makedirs(target, exist_ok=True)  # 递归创建；exist_ok 避免目录已存在时报错
print(f"  创建成功: {os.path.isdir(target)}")
print(f"  listdir 当前层: {os.listdir(tmp)}")

# os.walk：递归遍历，返回 (当前目录, 子目录列表, 文件列表)
for root, dirs, files in os.walk(tmp):
    depth = root[len(tmp):].count(os.sep)
    print(f"  {'  ' * depth}{os.path.basename(root) or root}/ dirs={dirs} files={files}")

shutil.rmtree(tmp)


# ------------------------------------------------------------------------------
# 6. 回到 10_module/main.py 的那两行
# ------------------------------------------------------------------------------
#     BASE = os.path.dirname(os.path.abspath(__file__))
#     r = subprocess.run([sys.executable, "runnable.py"], cwd=BASE, ...)
#
#   BASE     -> 拿到 main.py 所在目录，作为"基准目录"
#   cwd=BASE -> 让子进程以这个目录为工作目录启动
#               于是子进程里的 sys.path[0] 就是 BASE，import runnable 才能成功
#   同理：读配置、找模板、写输出，只要基于 BASE 拼路径，就不会受启动目录影响
#
# 一句话：__file__ 定位"我在哪"，abspath 消除相对路径的不确定性，
#        dirname 拿到目录，join 拼出稳定路径；cwd 只决定相对路径怎么解析。
#
# 补充：
#   - 打包成 exe（PyInstaller）等场景 __file__ 可能不存在，要用 sys.executable；
#   - 新项目更推荐 pathlib：Path(__file__).resolve().parent，见 04_pathlib.py