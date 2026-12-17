# ==============================================================================
# 结构化文件：JSON 与 CSV 的读写
# 日常见的配置文件、接口数据、表格导出，基本都用这两种格式
# ==============================================================================

import csv
import json
import os
import shutil
import tempfile

tmp = tempfile.mkdtemp(prefix="py_struct_")
print(f"临时目录: {tmp}")


# ------------------------------------------------------------------------------
# 1. JSON：dict/list 与文件互转
# ------------------------------------------------------------------------------
print("\n=== 1. JSON 读写 ===")
data = {
    "name": "小明",
    "age": 20,
    "tags": ["python", "ai"],
    "score": 95.5,
    "active": True,
    "extra": None,
}

json_path = os.path.join(tmp, "data.json")

# dump: Python 对象 -> 文件；ensure_ascii=False 才能保留中文不变成 \uXXXX
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print(f"写入的文件内容:\n{open(json_path, encoding='utf-8').read()}")

# load: 文件 -> Python 对象
with open(json_path, encoding="utf-8") as f:
    loaded = json.load(f)
print(f"读回类型: {type(loaded).__name__}，name = {loaded['name']}")


# ------------------------------------------------------------------------------
# 2. JSON 字符串互转：dumps / loads（常用于接口调试）
# ------------------------------------------------------------------------------
print("=== 2. dumps / loads ===")
text = json.dumps(data, ensure_ascii=False)
print(f"dumps: {text[:60]}...")
print(f"loads 回去: {json.loads(text)['tags']}")


# ------------------------------------------------------------------------------
# 3. CSV：表格数据，用 DictWriter / DictReader 按字段名读写
# ------------------------------------------------------------------------------
print("\n=== 3. CSV 读写 ===")
rows = [
    {"id": 1, "name": "小明", "score": 95},
    {"id": 2, "name": "小红", "score": 88},
    {"id": 3, "name": "小刚", "score": 72},
]

csv_path = os.path.join(tmp, "scores.csv")
# newline="" 是官方推荐写法：避免 Windows 下写出多余空行
with open(csv_path, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["id", "name", "score"])
    writer.writeheader()   # 先写表头
    writer.writerows(rows)  # 再写数据行

with open(csv_path, encoding="utf-8") as f:
    print(f.read())

# 读回来：每行是一个 dict，且所有值都是字符串（数字要自己 int() 转换）
with open(csv_path, encoding="utf-8", newline="") as f:
    for row in csv.DictReader(f):
        total = int(row["score"]) + 10
        print(f"  id={row['id']} {row['name']} 加分后 {total}（原值类型 {type(row['score']).__name__}）")


# ------------------------------------------------------------------------------
# 4. 选型建议
# ------------------------------------------------------------------------------
#   JSON：嵌套结构、配置、接口数据；缺点是不适合超大表格（要整体加载）
#   CSV ：纯二维表格、Excel 可打开；缺点是类型信息丢失，只当字符串读
#   更大的数据量 → 数据库或 parquet，而不是这两种

shutil.rmtree(tmp)
print(f"\n清理完成: {os.path.exists(tmp)}")