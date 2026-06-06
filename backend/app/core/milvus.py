"""
Milvus向量数据库配置
"""
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.core.config import settings


# Milvus连接
milvus_connection = None


async def init_milvus():
    """初始化Milvus连接"""
    connections.connect(
        alias="default",
        host=settings.MILVUS_HOST,
        port=settings.MILVUS_PORT
    )

    # 如果集合不存在，创建集合
    if not utility.has_collection(settings.MILVUS_COLLECTION):
        create_knowledge_collection()


def create_knowledge_collection():
    """创建知识库集合"""
    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="text", dtype=DataType.VARCHAR, max_length=65535),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=768),
        FieldSchema(name="source", dtype=DataType.VARCHAR, max_length=500),
        FieldSchema_name("category", dtype=DataType.VARCHAR, max_length=100),
        FieldSchema(name="metadata", dtype=DataType.VARCHAR, max_length=1000)
    ]

    schema = CollectionSchema(fields, description="灵山胜境知识库")
    collection = Collection(settings.MILVUS_COLLECTION, schema)

    # 创建索引
    index_params = {
        "metric_type": "COSINE",
        "index_type": "IVF_FLAT",
        "params": {"nlist": 1024}
    }
    collection.create_index("embedding", index_params)


def get_collection() -> Collection:
    """获取Milvus集合"""
    return Collection(settings.MILVUS_COLLECTION)
