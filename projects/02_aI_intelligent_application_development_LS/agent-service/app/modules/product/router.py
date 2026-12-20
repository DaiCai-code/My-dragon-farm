from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.infra.database import get_session
from app.modules.product.schemas import ProductResponse
from app.modules.product.service import ProductService
from decimal import Decimal
from fastapi import Query

logger = get_logger(__name__)

#第一步：定义一个APIRouter对象，将接口绑定在该路由上
product_router = APIRouter()


def get_service(session: AsyncSession = Depends(get_session)):
    product_service = ProductService(session)
    return product_service


# 开发产品查询接口
@product_router.get("/api/v1/products",response_model=list[ProductResponse])
async def get_products(category:str|None = None,service:ProductService = Depends(get_service)):
    logger.info("接收产品查询请求", category=category)

    #调用service完成业务逻辑的处理
    #因为service层拿到session,所以创建对象时,需要将会话传递给service层

    product_results = await service.get_products(category)

    #3.拿到service层的响应结果后,再给前端
    logger.info("产品查询请求处理完成", category=category, count=len(product_results))
    return product_results   #list[Product]

# 根据类别和条件获取候选产品信息
@product_router.get("/api/v1/products/candidates", response_model=list[ProductResponse])
async def list_candidates(
        categories: list[str] = Query(min_length=1),
        premium_min: Decimal | None = None,
        limit_per_category: int = 5,
        service:ProductService = Depends(get_service),
) -> list[ProductResponse]:

    logger.info(
        "接收候选产品查询请求",
        categories=categories,
        premium_min=premium_min,
        limit_per_category=limit_per_category,
    )

    product_results = await service.list_candidates(
        categories=categories,
        premium_min=premium_min,
        limit_per_category=limit_per_category,
    )

    logger.info("候选产品查询请求处理完成", count=len(product_results))
    return product_results