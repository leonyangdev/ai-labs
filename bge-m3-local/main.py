from FlagEmbedding import BGEM3FlagModel

model = BGEM3FlagModel(
    "BAAI/bge-m3",
    devices=["mps"],
    use_fp16=True,
)

sentences = [
    "什么是 RAG 技术？",
    "RAG 是一种检索增强生成技术。",
]

result = model.encode(
    sentences,
    batch_size=4,
    max_length=1024,
    return_dense=True,
    return_sparse=True,
    return_colbert_vecs=True,
)

print("稠密向量：")
print(result["dense_vecs"])

print("稀疏向量：")
print(result["lexical_weights"])

print("ColBERT 多向量：")
print(result["colbert_vecs"])