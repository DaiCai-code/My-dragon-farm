from langchain_milvus import BM25BuiltInFunction, Milvus
from langchain_ollama import OllamaEmbeddings
from app.core.config import settings
from app.rag.pipeline import RAGPipeline
from app.rag.retriever import ParentChunkRetriever
from app.core.logging import get_logger

logger = get_logger(__name__)

# 1.初始化向量模型
_embeddings = OllamaEmbeddings(
    model="qwen3-embedding:0.6b",
    dimensions=1024,
)

# 2.初始化VectorStore
_vector_store = Milvus(
    embedding_function=_embeddings,
    collection_name="insurance_collection",
    builtin_function=BM25BuiltInFunction(
        analyzer_params={"type": "chinese"}
    ),
    vector_field=["dense", "sparse"],
    connection_args={"uri": settings.rag.milvus_url},
    auto_id=True,
)

# 3.创建模块级Pipeline和Retriever
# 这是给脚本用的
pipeline = RAGPipeline(_vector_store)
# 这是调用工具的时候用的
retriever = ParentChunkRetriever(_vector_store)
logger.info("RAG资源加载完成")

def close_rag() -> None:
    """关闭RAG组件"""
    # 关闭mineru连接
    pipeline.close()
    # 关闭向量存储连接
    _vector_store.client.close()
    logger.info("RAG资源已关闭")
