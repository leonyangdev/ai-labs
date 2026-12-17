# ==============================================================================
# 文件读写：文本 / 二进制 / 编码 / 大文件逐行处理
# 所有示例都在临时目录里做，跑完自动删除，不污染项目目录
# ==============================================================================

import os
import shutil
import tempfile

tmp = tempfile.mkdtemp(prefix="py_file_")
print(f"临时目录: {tmp}")
path = os.path.join(tmp, "demo.txt")


# ------------------------------------------------------------------------------
# 1. 写文本：w 覆盖写，必须指定 encoding
# ------------------------------------------------------------------------------
print("\n=== 1. 写文本 ===")
with open(path, "w", encoding="utf-8") as f:
    f.write("第一行：你好\n")
    f.write("第二行：Python\n")
print(f"写入完成，文件大小: {os.path.getsize(path)} bytes")


# ------------------------------------------------------------------------------
# 2. 读文本：read() 一次性读完整个文件
# ------------------------------------------------------------------------------
print("\n=== 2. read() 一次性读完 ===")
with open(path, encoding="utf-8") as f:
    content = f.read()
print(repr(content))


# ------------------------------------------------------------------------------
# 3. 按行迭代：最常用、最省内存的读法
# ------------------------------------------------------------------------------
print("\n=== 3. 按行迭代 ===")
with open(path, encoding="utf-8") as f:
    for lineno, line in enumerate(f, 1):
        print(f"  第 {lineno} 行: {line.rstrip()}")  # rstrip 去掉行尾换行符


# ------------------------------------------------------------------------------
# 4. readline / readlines 的区别
# ------------------------------------------------------------------------------
print("\n=== 4. readline / readlines ===")
with open(path, encoding="utf-8") as f:
    print(f"  readline(): {f.readline()!r}")   # 只读一行，文件指针前进
    print(f"  readlines(): {f.readlines()}")   # 剩下的全部读成列表（大文件慎用）


# ------------------------------------------------------------------------------
# 5. 追加：a 模式不会清空原文件
# ------------------------------------------------------------------------------
print("\n=== 5. 追加写入 a ===")
with open(path, "a", encoding="utf-8") as f:
    f.write("第三行：追加的内容\n")
with open(path, encoding="utf-8") as f:
    print(f"  现在共 {len(f.readlines())} 行")


# ------------------------------------------------------------------------------
# 6. 二进制读写：wb / rb，内容必须是 bytes
# ------------------------------------------------------------------------------
print("\n=== 6. 二进制读写 ===")
bin_path = os.path.join(tmp, "demo.bin")
raw = "中文内容".encode("utf-8")  # str -> bytes
with open(bin_path, "wb") as f:
    f.write(raw)
with open(bin_path, "rb") as f:
    data = f.read()
print(f"  读到 {len(data)} 字节: {data!r}")
print(f"  解码回字符串: {data.decode('utf-8')}")


# ------------------------------------------------------------------------------
# 7. 编码坑：用错编码读，要么乱码要么直接报错
# ------------------------------------------------------------------------------
print("\n=== 7. 编码坑 ===")
# 用 gbk 解码 utf-8 字节：大概率 UnicodeDecodeError
try:
    data.decode("gbk")
except UnicodeDecodeError as e:
    print(f"  gbk 解码 utf-8 字节失败: {e}")

# 用 latin-1 解码不会报错，但得到的是乱码（它把每个字节当字符）
print(f"  latin-1 解码结果（乱码）: {data.decode('latin-1')}")
print("  → 读写文本一律显式写 encoding='utf-8'，别依赖系统默认值")


# ------------------------------------------------------------------------------
# 8. 大文件：逐行流式处理，不要一次性 read()/readlines()
# ------------------------------------------------------------------------------
print("\n=== 8. 大文件逐行统计 ===")
big_path = os.path.join(tmp, "big.log")
with open(big_path, "w", encoding="utf-8") as f:
    for i in range(1000):
        f.write(f"2024-05-20 INFO 第 {i} 条日志\n")

count = 0
error_count = 0
with open(big_path, encoding="utf-8") as f:
    for line in f:  # 每次只把一行载入内存
        count += 1
        if "ERROR" in line:
            error_count += 1
print(f"  共 {count} 行，其中 ERROR {error_count} 行（内存占用恒定）")

# 临时目录用完手动清理（等价于 with tempfile.TemporaryDirectory() 的自动清理）
shutil.rmtree(tmp)
print(f"\n清理完成，目录还在吗: {os.path.exists(tmp)}")