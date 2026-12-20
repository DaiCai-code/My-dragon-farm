from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.modules.product.repository import ProductRepository
from decimal import Decimal
from app.modules.product.models import Product

logger = get_logger(__name__)


class ProductService:
    def __init__(self,session:AsyncSession):
        self.session = session
        self.repository = ProductRepository(self.session)


    # 根据类别获取产品信息
    async def get_products(self,category:str|None = None):

        logger.info("查询产品信息", category=category)
        products = await self.repository.get_products(category)
        if not products:
            logger.warning("未查询到产品信息", category=category)
        else:
            logger.info("产品信息查询完成", category=category, count=len(products))
        return products

    # 根据类别和条件获取候选产品信息
    async def list_candidates(
            self,
            categories: list[str],
            premium_min: Decimal | None,
            limit_per_category: int,
    ) -> list[Product]:
        # 去重并保持原有顺序，避免同一类别被重复查询
        unique_categories = list(dict.fromkeys(categories))
        logger.info(
            "筛选候选产品",
            categories=unique_categories,
            premium_min=premium_min,
            limit_per_category=limit_per_category,
        )

        candidate_products: list[Product] = []

        for category in unique_categories:
            products = await self.repository.find_limited_by_category(
                category=category,
                premium_min=premium_min,
                limit=limit_per_category,
            )
            if not products:
                logger.warning("该类别下无符合条件的候选产品", category=category)
            candidate_products.extend(products)

        logger.info("候选产品筛选完成", count=len(candidate_products))
        return candidate_products