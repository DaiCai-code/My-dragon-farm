from typing import Any

from langchain_core.documents import Document

from app.modules.product.models import Product
from pathlib import Path
from app.core.config import APP_ROOT
from mineru import MinerU
from langchain.chat_models import init_chat_model
from uuid import uuid4
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_milvus import Milvus
from app.core.config import settings
from app.rag.repository import ParentChunkRepository
from app.infra.database import AsyncSessionFactory
from app.rag.models import ParentChunk

MARKDOWN_OPTIMIZATION_PROMPT = """
下面这份Markdown文档是从保险条款PDF解析得来，由于PDF中的各个小节是以表格形式存在，所以解析时出现错乱。你分析内容，帮我转为格式正确的Markdown，特别是标题编号要正确。
- 标题等级要从1级标题开始，逐层增加，目录和文档名不计入标题等级。
- 输出结果中不要包含正文开始之前的部分。
- 输出结果只包含Markdown正文，不要解释或代码围栏。
- 不要修改保险条款。
""".strip()

class RAGPipeline:

    def __init__(self,vector_store:Milvus):
        self.vector_store = vector_store
        self.mineru = MinerU(settings.rag.mineru_token)
        self.llm = init_chat_model(
            "deepseek-v4-flash",
            api_key=settings.llm.api_key,
            extra_body={'thinking': {'type': 'disabled'}},
            max_tokens=10000
        )
        # 1.准备TextSpliter
        # 1.1.markdown切分器，切父块
        self.markdown_splitter = MarkdownHeaderTextSplitter(
            headers_to_split_on=[
                ("#", "h1"),
                ("##", "h2"),
                ("###", "h3"),
                ("####", "h4"),
            ],
            strip_headers=True,
        )
        # 1.2.递归切分器，切子块
        self.child_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "；", ";", "，", ","],
            keep_separator="end",
        )

    async def ingest(self,product:Product):
        #第一步:  读取该产品的条款名称,加载条款内容
        # 获取产品对应的条款及路径
        doc = await self._load_document(product)

        #第二步: 文档优化
        markdown = await self._optimize_document(doc)

        #第三步: 子父块切分
        child_chunks, parent_chunks = await self._split_document(markdown, product)

        #第四步: 子块入库
        await self._save_child_chunks(child_chunks, product)

        #第五步: 父块入传统库
        await self._save_parent_chunks(parent_chunks, product)


    async def _save_parent_chunks(self, parent_chunks: list[ParentChunk], product: Product):
        # 获取session
        async with AsyncSessionFactory() as session:
            # 开启事务
            async with session.begin():
                # 创建持久层对象
                repository = ParentChunkRepository(session)
                # 先调用删除方法，删除该产品下旧的父块
                await repository.delete_by_product_id(product.id)
                # 添加该产品新的父块内容
                repository.add_all(parent_chunks)


    async def _save_child_chunks(self, child_chunks: list[Document], product: Product):
        # 如果向量库中已经存储过该产品对应的子块内容, 再添加该产品新的子块时,应该先删除该产品对应旧子块
        self.vector_store.delete(expr=f"product_id == {product.id}")
        # 子块添加到向量库
        self.vector_store.add_documents(child_chunks)



    async def _split_document(self, markdown: str | list[str | dict[Any, Any]], product: Product) -> tuple[
        list[Document], list[ParentChunk]]:

        # list(document,....)
        parent_docs = self.markdown_splitter.split_text(markdown)

        # 定义一个列表,用来接收父块对象
        parent_chunks: list[ParentChunk] = []
        # 定义一个列表，用来接收每一个子块内容
        child_chunks: list[Document] = []
        # 遍历父块
        for parent_doc in parent_docs:
            # 提取父块在当前条款文件中的标题路径
            section_path = list(parent_doc.metadata.values())
            # 提取父块的各项内容,封装到对象中
            parent_chunk = ParentChunk(
                id=uuid4(),
                product_id=product.id,
                clause_name=product.clause_name,
                section_path=section_path,
                content=parent_doc.page_content
            )
            # 将父块对象添加到列表中
            parent_chunks.append(parent_chunk)

            # 1. 父块的元数据是什么结构， 以后的子块元数据就是什么结构
            # 2. 子块的元数据中要包含parent_id , product_id
            #    只需要将父块的元素据改为 有parent_id , product_id 。key即可
            parent_doc.metadata = {
                "parent_id": str(parent_chunk.id),
                "product_id": parent_chunk.product_id,
            }
            # 对获取的父块进行切分：使用递归切分
            child_docs = self.child_splitter.split_documents([parent_doc])

            # 切分后的子块是不含所属标题，所以为了提升问题的检索准确度，可以将子块所属的标题存储到子块内容中
            # 子块所属的标题，已经被提取到了section_path，所以只需要将section_path追加在内容中即可
            path_str = "\n".join(section_path)+"\n"
            for child_doc in child_docs:
                child_doc.page_content = path_str + child_doc.page_content
            # 将该父块切分后的子块列表 存储到一个公共的列表中
            child_chunks.extend(child_docs)
        return child_chunks, parent_chunks



    async def _optimize_document(self, doc: str | None) -> str | list[str | dict[Any, Any]]:
        response = self.llm.invoke([
            {"role": "system", "content": MARKDOWN_OPTIMIZATION_PROMPT},
            {"role": "user", "content": doc},
        ])
        markdown = response.content
        return markdown


    async def _load_document(self, product: Product) -> str | None:
        clause_name = product.clause_name
        # clause_path = f"../../app/data/raw/kb/{clause_name}"
        clause_path = Path(APP_ROOT / "data" / "raw" / "kb" / clause_name)

        # 使用MinerU提取条款内容
        result = self.mineru.extract(str(clause_path))
        doc = result.markdown
        return doc

    def close(self):
        """关闭mineru连接"""
        self.mineru.close()

# """
#  我已经在app.rag包写好了rag的pipeline了，你在scripts下写一个脚本ingest_rag.py，
# 初始化Pipeline，调用app.modules.product包下的service.py，查询所有products，
# 然后调用Pipeline，实现rag知识库构建。
# """