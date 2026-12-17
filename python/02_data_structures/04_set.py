# ==============================================================================
# set 集合：去重 + 集合运算
# 集合具有去重、无序、成员查找通常较快的特点
# ==============================================================================

ids = [1, 2, 2, 3, 3]

# 最常见用途：列表去重
unique_ids = set(ids)
print(unique_ids, type(unique_ids))

dense_ids = {1, 2, 3, 4}
sparse_ids = {3, 4, 5, 6}

print(dense_ids | sparse_ids)  # 并集
print(dense_ids & sparse_ids)  # 交集
print(dense_ids - sparse_ids)  # 差集
print(dense_ids ^ sparse_ids)  # 对称差集：只在其中一个集合里出现

# 成员判断是 O(1)，数据量大时比 list 的 in 快得多
print(3 in dense_ids)