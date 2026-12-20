from contextlib import asynccontextmanager

from fastapi import FastAPI
import logging
from fastapi import Request
from fastapi.responses import JSONResponse

from app.db.database import init_database, close_db
from app.routers.chat import chat_router
from app.routers.presets import preset_router
from app.routers.sessions import session_router

#配置 logging 的基础配置 （日志级别、日志格式）
logging.basicConfig(
     level=logging.INFO,
     format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

@asynccontextmanager
async def init_db(app: FastAPI):
    #在启动项目时创建数据库的链接，避免提前创建，造成资源浪费
    init_database()

    yield
    #在关闭项目时，关闭数据库连接
    print("关闭数据库引擎")
    close_db()

#创建一个fastapi实例对象
app = FastAPI(title="AI智能伴侣",description="一个基大模型的的智能伴侣,可以按照你的需求进行对话",version="1.1",lifespan=init_db)

app.include_router(chat_router)
app.include_router(preset_router)
app.include_router(session_router)



#定义一个自定义异常处理器
#作用：将接口中出现异常，统统可以被自定义的异常处理器捕获到，捕获到之后，可以在函数中，定义自己的处理方案
#     也可以按照前端需要的格式，响应数据
# from fastapi import Request
# from fastapi.responses import JSONResponse
@app.exception_handler(Exception)
def handle_exception(request: Request, e: Exception):
    """
    全局异常处理器
    :param request:请求对象（包含请求中的各种参数，比如请求路径、请求方法、请求头、请求体等）
    :param e:捕获到的异常对象
    :return:响应给前端的数据
    """
    logging.error(f"异常信息原因: {e}")
    logging.error(f"出现异常的方法: {request.method}")
    logging.error(f"出现异常的请求路径: {request.url}")
    logging.error(f"出现异常的请求头信息: {request.headers}")
    #from fastapi.responses import JSONResponse # 导入JSONResponse
    return JSONResponse(content={"code": 500, "message": "后端代码异常，请联系开发人员即时排查","data": None})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app,host="0.0.0.0",port=8000)
