from langchain_milvus import Milvus
from pymilvus import Function, FunctionType

from app.infra.database import AsyncSessionFactory
from app.rag.repository import ParentChunkRepository


def create_cross_encoder_ranker(queries: list[str]):
    return Function(
        name="dashscope_semantic_ranker",  # ranker名词，唯一即可
        input_field_names=["text"],  # 原始文档字段
        function_type=FunctionType.RERANK,  # ranker类型，这里是固定值
        params={
            "reranker": "model",  # rerank类型，基于模型rerank，也就是cross-encoder
            "provider": "ali",  # rerank模型提供者
            "model_name": "gte-rerank-v2",  # rerank模型名称
            "queries": queries,  # 查询条件
            "max_client_batch_size": 5,  # 单批次中处理的文档最大数量
        },
    )


class ParentChunkRetriever:

    def __init__(self,vector_store:Milvus):
        self.vector_store = vector_store


    #"等待期是多久？",2,1
    async def retrieve(self, query: str,k:int,product_id:int):

        #第一步： 完成知识库的片段检索
        # list[Document]   Document(metadata, page_content)
        child_results = self.vector_store.similarity_search(
            query=query,
            k=k,
            #fetch_k=10,
            reranker=create_cross_encoder_ranker([query]),
            expr=f"product_id == {product_id}",
        )

        #第二步： 从子块中提取父块id
        parent_ids:list[str] = []
        for child_chunk in child_results:
            parent_ids.append(child_chunk.metadata.get("parent_id"))
        # 1001，1001，1002

        #提取出来的父块id有可能有重复的，去重
        parent_ids = list(dict.fromkeys(parent_ids))
        #  1001，1002

        #如果没有检索出问题相近的知识片段，提取出来的父块id为空的，返回空列表
        if not parent_ids:
            return []

        #第三步：  根据父块id，检索父块内容
        async with AsyncSessionFactory() as session:
            # 创建持久层对象
            repository = ParentChunkRepository(session)
            parent_results = await repository.get_parent_chunks(parent_ids)


        return parent_results