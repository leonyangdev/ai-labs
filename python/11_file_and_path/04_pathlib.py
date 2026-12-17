# ==============================================================================
# pathlib：面向对象的路径操作（官方推荐的新写法）
# 对比 03_os_path_and_dunder_file.py 的 os.path 风格，这里用 Path 对象 + / 运算符
# ==============================================================================

import shutil
import tempfile
from pathlib import Path

# ------------------------------------------------------------------------------
# 1. 拿到"当前脚本所在目录"的 pathlib 写法
# ------------------------------------------------------------------------------
print("=== 1. Path 与 BASE ===")
here = Path(__file__)
print(f"__file__         : {here}")
print(f"resolve()        : {here.resolve()}")          # 转绝对路径并解析 ..
print(f"parent           : {here.resolve().parent}")   # 所在目录
print(f"name / stem / suffix: {here.name} / {here.stem} / {here.suffix}")
print(f"parts            : {here.parts[-3:]}")

BASE = Path(__file__).resolve().parent
print(f"BASE = Path(__file__).resolve().parent -> {BASE}")


# ------------------------------------------------------------------------------
# 2. 用 / 拼路径，比 os.path.join 更直观
# ------------------------------------------------------------------------------
print("\n=== 2. 用 / 拼路径 ===")
p = BASE / "data" / "demo.txt"
print(f"BASE / 'data' / 'demo.txt' = {p}")
print(f"等价 os.path.join          = {BASE.joinpath('data', 'demo.txt')}")


# ------------------------------------------------------------------------------
# 3. 读写文本：一行代码搞定（适合小文件）
# ------------------------------------------------------------------------------
print("\n=== 3. read_text / write_text ===")
tmp = Path(tempfile.mkdtemp(prefix="py_pathlib_"))
file = tmp / "demo.txt"

file.write_text("你好，pathlib\n第二行\n", encoding="utf-8")  # 写入
print(f"read_text(): {file.read_text(encoding='utf-8')!r}")
print(f"exists: {file.exists()}, size: {file.stat().st_size} bytes")


# ------------------------------------------------------------------------------
# 4. 目录操作与遍历
# ------------------------------------------------------------------------------
print("\n=== 4. 目录与遍历 ===")
sub = tmp / "a" / "b"
sub.mkdir(parents=True, exist_ok=True)  # 递归创建，已存在不报错

(sub / "x.txt").write_text("x", encoding="utf-8")
(sub / "y.txt").write_text("y", encoding="utf-8")
(tmp / "z.py").write_text("print('z')", encoding="utf-8")

# iterdir：只列当前层；glob：模式匹配；rglob：递归匹配
print(f"iterdir : {sorted(p.name for p in tmp.iterdir())}")
print(f"glob *.py: {sorted(p.name for p in tmp.glob('*.py'))}")
print(f"rglob *.txt: {sorted(str(p.relative_to(tmp)) for p in tmp.rglob('*.txt'))}")


# ------------------------------------------------------------------------------
# 5. 常见路径变换
# ------------------------------------------------------------------------------
print("\n=== 5. 路径变换 ===")
f = tmp / "report.csv"
print(f"with_suffix('.json'): {f.with_suffix('.json')}")
print(f"with_name('new.csv'): {f.with_name('new.csv')}")
print(f"relative_to(tmp)    : {f.relative_to(tmp)}")
print(f"is_file / is_dir    : {f.is_file()} / {tmp.is_dir()}")
print(f"parent.parent       : {f.parent.parent == tmp.parent}")


# ------------------------------------------------------------------------------
# 6. os.path 与 pathlib 对照表
# ------------------------------------------------------------------------------
#   需求                  os.path 写法                          pathlib 写法
#   当前脚本目录          os.path.dirname(os.path.abspath(__file__))   Path(__file__).resolve().parent
#   拼路径                os.path.join(a, "b", "c")             Path(a) / "b" / "c"
#   是否存在              os.path.exists(p)                     Path(p).exists()
#   是否文件/目录         os.path.isfile(p) / isdir(p)          p.is_file() / p.is_dir()
#   文件名/扩展名         os.path.basename(p) / splitext(p)[1]  p.name / p.suffix
#   创建目录              os.makedirs(p, exist_ok=True)         Path(p).mkdir(parents=True, exist_ok=True)
#   遍历子项              os.listdir(p) / os.walk(p)            p.iterdir() / p.glob("*.py") / p.rglob(...)
#   读整个文本            open(p).read()                        p.read_text(encoding="utf-8")
#   写整个文本            open(p, "w").write(s)                 p.write_text(s, encoding="utf-8")
#
# 建议：新代码统一用 pathlib；路径全部当"对象"传递，比传递字符串更不容易出错。

shutil.rmtree(tmp)
print(f"\n清理完成: {tmp.exists()}")