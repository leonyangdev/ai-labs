from elasticsearch import Elasticsearch

es = Elasticsearch("http://localhost:9200")

# 检查连接
print(es.ping())

# 创建索引
if not es.indices.exists(index="demo"):
    es.indices.create(index="demo")

# 写入文档
es.index(
    index="demo",
    id="1",
    document={
        "content": "Elasticsearch 入门教程"
    },
    refresh="wait_for"
)

# 获取文档
result = es.get(index="demo", id="1")
print(result["_source"])

# 全文检索
result = es.search(
    index="demo",
    query={
        "match": {
            "content": "Elasticsearch"
        }
    }
)

print(result["hits"]["hits"])