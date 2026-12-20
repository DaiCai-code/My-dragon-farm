import time
from contextlib import asynccontextmanager
from uuid import uuid4
import structlog
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.common.exceptions import ApplicationError
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.modules.chat.router import chat_router
from app.modules.chat_thread.router import router as chat_thread_router
from app.modules.product.router import product_router
import sys
from app.infra.checkpointer import close_checkpointer, init_checkpointer
from app.agents.insurance_advisor import init_insurance_agent
from app.agents.orchestrator import init_insurance_graph


# 初始化日志系统
configure_logging(settings.logging.level)
logger = get_logger(__name__)

# 生命周期管理（预留）
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时输出关键配置摘要（不打印密码等敏感信息）
    logger.info(
        "应用启动中",
        app_name=settings.app.name,
        log_level=settings.logging.level,
        db_host=settings.db.host,
        db_port=settings.db.port,
        db_name=settings.db.name,
        pool_size=settings.db.pool_size,
        max_overflow=settings.db.max_overflow,
        chat_model=settings.llm.chat_model,
    )
    from app.infra.database import check_database, close_database
    from app.rag import close_rag  # 导入模块就会初始化
    try:
        # 1.检查业务数据库连接
        await check_database()

        # 2.初始化Checkpointer
        checkpointer = await init_checkpointer()

        # 3.初始化保险顾问Agent，挂到app.state上供路由的依赖注入使用
        # app.state.agent = init_insurance_agent(checkpointer)
        app.state.agent = await init_insurance_graph(checkpointer)
        logger.info(
            "应用启动完成",
            listen=f"http://{settings.app.host}:{settings.app.port}",
            docs="/docs",
        )
        yield
    finally:
        logger.info("应用关闭中")
        # 4.关闭RAG资源
        close_rag()

        # 5.关闭Checkpointer连接池
        await close_checkpointer()

        # 6.关闭SQLAlchemy连接池
        await close_database()
        logger.info("应用已退出")


app = FastAPI(
    title=settings.app.name,
    lifespan=lifespan
)


@app.middleware("http")
async def log_request(request: Request, call_next):
    """记录每个请求的状态码与耗时。

    request_id/method/path 会写入 structlog 上下文，
    同一请求内后续所有日志都会自动带上这些字段，便于串联排查。
    """
    structlog.contextvars.bind_contextvars(
        request_id=uuid4().hex[:8],
        method=request.method,
        path=request.url.path,
    )
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "请求处理异常",
            duration_ms=round((time.perf_counter() - start) * 1000, 2),
        )
        raise
    else:
        logger.info(
            "请求处理完成",
            status_code=response.status_code,
            duration_ms=round((time.perf_counter() - start) * 1000, 2),
        )
        return response
    finally:
        structlog.contextvars.clear_contextvars()


# CORS配置，解决跨域问题（在请求日志中间件之后添加，保证它位于最外层）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建 app 后注册路由
app.include_router(product_router)
app.include_router(chat_thread_router)
app.include_router(chat_router)
@app.get("/health", summary="健康检测接口")
async def health_check() -> dict[str, str]:
    logger.info("执行健康检查")
    return {"status": "ok"}


# 统一处理异常信息：ApplicationError 的子类按其 status_code/code/message 返回
@app.exception_handler(ApplicationError)
def handle_exception(request: Request, exc: ApplicationError):
    # 5xx 视为服务端故障记 error，4xx 属于业务预期分支记 warning
    log = logger.error if exc.status_code >= 500 else logger.warning
    log(
        "业务异常",
        path=request.url.path,
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
    )
    return JSONResponse(
        status_code=exc.status_code,  # 异常中的status
        content={
            "code": exc.code,         # 异常中的code
            "message": exc.message,   # 异常中的message
        },
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
