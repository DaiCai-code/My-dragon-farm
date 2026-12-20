import asyncio
import sys
from pathlib import Path

# 直接运行 scripts 目录下的脚本时，把项目根目录加入导入路径
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Windows 管道默认 GBK，日志中含中文/emoji 会编码失败，这里统一强制 UTF-8
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from app.core.logging import configure_logging, get_logger

configure_logging()

from app.infra.database import AsyncSessionFactory, close_database
from app.modules.product.service import ProductService
from app.rag import close_rag, pipeline

logger = get_logger(__name__)


async def main() -> None:
    try:
        # 1.查询所有有效产品
        async with AsyncSessionFactory() as session:
            products = await ProductService(session).get_products()

        if not products:
            logger.warning("未查询到产品，跳过RAG知识库构建")
            return

        # 2.逐个产品构建知识库
        logger.info("开始构建RAG知识库", count=len(products))
        failed: list[str] = []
        for product in products:
            logger.info(
                "开始处理产品",
                product_id=product.id,
                product_name=product.name,
                clause_name=product.clause_name,
            )
            try:
                await pipeline.ingest(product)
            except Exception:
                logger.exception(
                    "产品知识库构建失败",
                    product_id=product.id,
                    clause_name=product.clause_name,
                )
                failed.append(product.name)
                continue
            logger.info("产品知识库构建完成", product_id=product.id)

        if failed:
            logger.warning(
                "RAG知识库构建结束，存在失败产品",
                success=len(products) - len(failed),
                failed=failed,
            )
        else:
            logger.info("RAG知识库构建完成✅️", count=len(products))
    finally:
        # 3.释放资源
        close_rag()
        await close_database()


if __name__ == "__main__":
    asyncio.run(main())
