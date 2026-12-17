# ==============================================================================
# list 列表：增删改查 + 自定义排序
# 列表可变、有序、允许重复，是最常用的容器
# ==============================================================================

documents = ["doc1", "doc2", "doc3"]
documents.append("doc4")           # 尾部追加一个
documents.extend(["doc5", "doc6"])  # 尾部追加多个
documents.insert(0, "doc0")        # 在指定下标插入

print(documents)

documents.remove("doc2")  # 按值删除，值不存在会报 ValueError
print(documents)

documents.pop()  # 默认移除最后一个元素
print(documents)

documents.pop(0)  # 移除指定 index 的元素
print(documents)

# ------------------------------------------------------------------------------
# 排序：key 指定排序依据，reverse 控制升降序
# ------------------------------------------------------------------------------
results = [
    {"id": 1, "score": 0.82},
    {"id": 2, "score": 0.95},
    {"id": 3, "score": 0.76},
]

results.sort(key=lambda x: x["score"], reverse=True)

print(results)