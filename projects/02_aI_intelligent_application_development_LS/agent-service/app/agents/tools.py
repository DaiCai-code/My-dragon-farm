from decimal import Decimal
from fastapi.encoders import jsonable_encoder
from langchain_core.tools import tool
from app.infra.database import AsyncSessionFactory, logger
from app.modules.product.service import ProductService
from app.rag import retriever


@tool
async def query_candidate_products(
        categories: list[str],
        premium_min: Decimal | None,
        limit_per_category: int
):
    """
    根据险种和保费条件查询可用于推荐的候选保险产品。当用户咨询具体保险产品或需要保险产品推荐时使用。

    Args:
        categories: 产品分类列表，可选值为 medical(医疗险)、critical_illness(重疾险)、life(寿险)、accident(意外险)。
        premium_min: 最低保费上限，可选参数，只返回最低保费小于该值的产品。
        limit_per_category: 每个险种最多返回的产品数量，可选参数，默认5。
    """
    logger.info("调用了query_candidate_products工具")
    async with AsyncSessionFactory() as session:
        service = ProductService(session)
        products = await service.list_candidates(categories, premium_min, limit_per_category)
        return jsonable_encoder(products)



@tool
async def query_product_clause(query:str,product_id: str):
    """
    查询指定保险产品的产品条款。
    Args:
        query: 查询问题。
        product_id: 保险产品ID。
    """
    logger.info("调用了query_product_clause工具")
    logger.info(f"query: {query}, product_id: {product_id}")
    parent_chunks = await retriever.retrieve(query,5,product_id)

    if not parent_chunks:
        return "没有查询到相关条款"

    result = ""
    for chunk in parent_chunks:
        result += "章节:"+ ">".join(chunk.section_path)
        result += "内容:"+ chunk.content + "\n\n"

    return result
