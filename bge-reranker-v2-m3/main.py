from FlagEmbedding import FlagReranker

reranker = FlagReranker(
    "BAAI/bge-reranker-v2-m3",
    devices=["mps"],
    use_fp16=False,
)

scores = reranker.compute_score(
    [
        ["什么是 RAG？", "RAG 是一种检索增强生成技术。"],
        ["什么是 RAG？", "Python 是一种编程语言。"],
    ],
    normalize=True,
)

print(scores)