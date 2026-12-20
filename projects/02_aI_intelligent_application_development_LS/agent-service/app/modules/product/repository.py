from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.modules.product.models import Product

logger = get_logger(__name__)


class ProductRepository:

    def __init__(self,session:AsyncSession):
        self.session = session

    # 根据类别查询产品信息
    async def get_products(self,category:str|None = None):

        #1.组织查询条件
        conditions = [Product.status == "active"]
        if category:
            conditions.append(Product.category == category)

        #2.构建查询语句
        sql = select(Product).where(*conditions)
        logger.debug("执行产品查询", category=category)
        #3. 执行查询语句
        product_results = await self.session.execute(sql)
        product_results = product_results.scalars().all()
        logger.debug("产品查询完成", category=category, count=len(product_results))
        #4.返回结果
        return product_results

    #根据类别和条件获取候选产品信息
    async def find_limited_by_category(
            self,
            category: str,
            premium_min: Decimal | None,
            limit: int,
    ) -> list[Product]:
        conditions = [
            Product.status == "active",
            Product.category == category,
        ]
        if premium_min is not None:
            conditions.append(Product.min_premium < premium_min)

        logger.debug(
            "执行候选产品查询",
            category=category,
            premium_min=premium_min,
            limit=limit,
        )
        products = await self.session.scalars(
            select(Product)
            .where(*conditions)
            .order_by(
                Product.min_premium.asc().nullslast(),
                Product.id.asc(),
            )
            .limit(limit)
        )
        product_list = products.all()
        logger.debug("候选产品查询完成", category=category, count=len(product_list))
        return product_list