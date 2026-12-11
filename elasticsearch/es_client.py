from elasticsearch.helpers import bulk

from elasticsearch import Elasticsearch


class ElasticsearchClient:
    def __init__(self, host="http://localhost:9200"):
        self.client = Elasticsearch(host)

    def ping(self):
        return self.client.ping()

    def create_index(self, index, mappings):
        if not self.client.indices.exists(index=index):
            self.client.indices.create(index=index, mappings=mappings)

    def delete_index(self, index):
        if self.client.indices.exists(index=index):
            self.client.indices.delete(index=index)

    def insert(self, index, document, id=None):
        return self.client.index(
            index=index, id=id, document=document, refresh="wait_for"
        )

    def bulk_insert(self, index, documents):
        actions = [{"_index": index, "_source": doc} for doc in documents]

        return bulk(self.client, actions, refresh="wait_for")

    def get(self, index, id):
        result = self.client.get(index=index, id=id)
        return result["_source"]

    def update(self, index, id, document):
        return self.client.update(index=index, id=id, doc=document, refresh="wait_for")

    def delete(self, index, id):
        return self.client.delete(index=index, id=id, refresh="wait_for")

    def search(self, index, query, size=10):
        response = self.client.search(index=index, query=query, size=size)

        return [
            {"id": hit["_id"], "score": hit["_score"], "document": hit["_source"]}
            for hit in response["hits"]["hits"]
        ]

    def close(self):
        self.client.close()


def main():
    from es_client import ElasticsearchClient

    es = ElasticsearchClient()
    INDEX = "products"

    # 1. 检查连接
    print(es.ping())

    # 2. 创建索引（已存在则跳过）
    es.create_index(
        index=INDEX,
        mappings={
            "properties": {
                "name": {"type": "text"},
                "model": {"type": "keyword"},
                "category": {"type": "keyword"},
                "description": {"type": "text"},
                "price": {"type": "float"},
            }
        },
    )

    # 3. 新增文档
    es.insert(
        index=INDEX,
        id="1",
        document={
            "name": "工业三防平板",
            "model": "A100",
            "category": "tablet",
            "description": "采用 Intel N100 处理器",
            "price": 2999,
        },
    )

    # 4. 根据 ID 查询文档
    result = es.get(index=INDEX, id="1")
    print(result)

    # 5. 更新文档
    es.update(index=INDEX, id="1", document={"price": 3299})

    # 6. 批量新增文档
    es.bulk_insert(
        index=INDEX,
        documents=[
            {
                "name": "工业加固笔记本",
                "model": "B200",
                "category": "laptop",
                "description": "Intel Core i7 处理器",
                "price": 5999,
            },
            {
                "name": "安卓三防平板",
                "model": "C300",
                "category": "tablet",
                "description": "Qualcomm 处理器",
                "price": 1999,
            },
        ],
    )

    # 7. 查询全部文档
    results = es.search(index=INDEX, query={"match_all": {}})
    print(results)

    # 8. 全文检索
    results = es.search(index=INDEX, query={"match": {"description": "Intel"}}, size=5)
    print(results)

    # 9. 精确检索
    results = es.search(index=INDEX, query={"term": {"model": "A100"}})
    print(results)

    # 10. 组合查询
    results = es.search(
        index=INDEX,
        query={
            "bool": {
                "must": [{"match": {"description": "Intel"}}],
                "filter": [
                    {"term": {"category": "tablet"}},
                    {"range": {"price": {"lte": 5000}}},
                ],
            }
        },
        size=5,
    )
    print(results)

    # 11. 删除指定文档
    es.delete(index=INDEX, id="1")

    # 12. 删除整个索引（谨慎执行）
    # es.delete_index(index=INDEX)

    # 13. 关闭连接
    es.close()

if __name__ == "__main__":
    main()
