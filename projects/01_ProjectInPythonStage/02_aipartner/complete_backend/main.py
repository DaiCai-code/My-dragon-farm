import json
import os
from typing import Any
from fastapi import FastAPI, Depends
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from datetime import datetime
from openai import OpenAI
import logging
import time
from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession

from db import session_factory, AiPreset, AiSession, AiMessage

#配置 logging 的基础配置 （日志级别、日志格式）
logging.basicConfig(
     level=logging.INFO,
     format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

#创建当前模块的日志记录器
logger = logging.getLogger(__name__)

#创建一个fastapi实例对象
app = FastAPI(title="AI智能伴侣",description="一个基大模型的的智能伴侣,可以按照你的需求进行对话",version="1.1")

#创建一个openai客户端,指定模型的apikey及模型服务商地址
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)

#AI提示词模板
 # 系统提示词模板
SYSTEM_PROMPT_TEMPLATE = """你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
    规则：
        1. 每次只回1条消息
        2. 禁止任何场景或状态描述性文字
        3. 匹配用户的语言
        4. 回复简短，像微信聊天一样
        5. 有需要的话可以用❤️🌸等emoji表情
        6. 用符合伴侣性格的方式对话
        7. 回复的内容, 要充分体现伴侣的性格特征
        8. 不要太肉麻（比如想你之类的，就日常聊天）
    伴侣性格：
        - %s
    你必须严格遵守上述规则来回复用户。
    """

#定义响应结果的类型
class ApiResponse(BaseModel):
    code:int
    message:str
    data:Any = None

#定义接收创建会话参数的类型
class CreateSessionRequest(BaseModel):
    nick_name:str
    nature:str

#定义接收chat对话请求参数类型
class ChatRequest(BaseModel):
    message:str
    nature:str
    nick_name:str
    session_name:str

#在项目下新建一个sessions文件夹，用来保存以后新建的会话文件
SESSION_DIR = "sessions"
if not os.path.exists(SESSION_DIR):
    os.mkdir(SESSION_DIR)
#定义一个函数,根据会话名,获取该会话文件的路径
def get_session_path(session_name):
    return f"{SESSION_DIR}/{session_name}.json"

async def manage_session():
    logging.info("开始获取会话=======================================================")
    session = session_factory()
    try:
        yield session
    except Exception as e:
        logging.info("事务回滚成功=======================================================")
        await session.rollback()
        raise
    finally:
        await session.close()
    logging.info("关闭会话=======================================================")


#开发一个获取伴侣预设信息的接口
@app.get("/api/presets",summary="获取伴侣预设信息",response_model=ApiResponse,description="获取伴侣预设信息接口",tags=["伴侣信息"])
async def load_presets(session:AsyncSession = Depends(manage_session)):
    logger.info("获取伴侣预设信息start~~~")

    sql1 = select(AiPreset).order_by(AiPreset.sort_order)
    load_data = await session.execute(sql1)
    load_data = load_data.scalars().all()
    result = jsonable_encoder(load_data)

    return ApiResponse(code=200,message="获取伴侣预设信息成功",data=result)

#定义一个新建会话的接口
@app.post("/api/sessions",summary="新建会话",response_model=ApiResponse,description="新建会话接口",tags=["会话管理"])
async def create_session(request:CreateSessionRequest,session:AsyncSession = Depends(manage_session)):
    logging.info("创建会话start~~~")
    logging.info(f"接收前端传递的参数为：{request}")

    # 需求: 接收前端传入的参数,以及会话名 存储到表中  ai_session
    file_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")


    # 2.构建新增的语句
    session.add(AiSession(nick_name=request.nick_name, nature=request.nature,
                          session_name=file_name,create_time = datetime.now(),update_time= datetime.now()))
    # 3.提交
    await session.commit()


    # 5. 将创建的会话名响应给前端
    return ApiResponse(code=200, message="创建会话成功", data=file_name)

#AI对话接口
@app.post("/api/chat",summary="AI对话",response_model=ApiResponse,description="AI对话接口",tags=["AI对话"])
async def chat(request:ChatRequest,session:AsyncSession = Depends(manage_session)):
    logger.info("AI对话start~~~")
    logger.info("接收前端传递的参数为：%s", request)

    #第一步: 根据会话名称,查询该会话中的历史记录

    session_data_sql = select(AiSession).where(AiSession.session_name == request.session_name)
    session_data = await session.execute(session_data_sql)
    session_data = session_data.scalars().one()
    message_data_sql = select(AiMessage).where(AiMessage.session_id == session_data.id)
    message_data = await session.execute(message_data_sql)
    message_data = message_data.scalars().all()

    #第二步: 调用大模型,将历史记录发给模型实现对话
    messages = [{"role": "system", "content": SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)}]
    for msg in message_data:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": request.message})
    # 将构建的完整信息，发送给大模型
    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
        stream=False,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "disabled"}},
    )
    logger.info("调用大模型完成")
    #第三步: 获取模型的回复结果
    ai_response= response.choices[0].message.content
    #第四步: 将最新一轮的对话信息,更新到会话文件中
    session.add(AiMessage(session_id=session_data.id, role="user", content=request.message,create_time=datetime.now()))
    session.add(AiMessage(session_id=session_data.id, role="assistant", content=ai_response,create_time=datetime.now()))
    #用户可能在本次对话时，修改了对话的伴侣预设信息，需要更新
    session_update_sql = update(AiSession).where(AiSession.id == session_data.id).values(nick_name=request.nick_name, nature=request.nature)
    await session.execute(session_update_sql)
    # session_data.nick_name = request.nick_name
    # session_data.nature = request.nature
    # session_data.update_time = datetime.now()
    #提交关闭
    await session.commit()

    #第五步: 返回AI的结果给前端
    return ApiResponse(code = 200,message="AI对话成功",data = ai_response)

#加载会话列表
@app.get("/api/sessions",summary="加载会话列表",response_model=ApiResponse,description="获取所有会话列表，按时间降序排列（最新的会话在最前面）",tags=["会话管理"])
async def get_sessions(session:AsyncSession = Depends(manage_session)):
    logger.info("加载会话列表start~~~")
    # 需求： 从会话表中查询每一条数据的会话名称给前端响应

    # 2. 构建查询语句
    sql = select(AiSession.session_name).order_by(AiSession.create_time.desc())
    # 3. 执行sql
    session_names = await session.execute(sql)
    session_names = session_names.scalars().all()


    return ApiResponse(code=200, message="加载会话列表成功", data=session_names)

# 加载指定会话
@app.get("/api/sessions/{session_name}",summary="加载指定会话",response_model=ApiResponse,description="获取指定会话的详细信息，包括聊天记录，伴侣设置等",tags=["会话管理"])
async def get_session(session_name: str,session:AsyncSession = Depends(manage_session)):     # 请求示例：/api/sessions/2026-05-25_10-47-15
    logger.info("加载指定会话start~~~，会话名：%s", session_name)

    sql = select(AiSession).where(AiSession.session_name == session_name)
    session_data = await session.execute(sql)
    session_data = session_data.scalars().one()

    sql1 = select(AiMessage).where(AiMessage.session_id == session_data.id)
    message_data = await session.execute(sql1)
    message_data = message_data.scalars().all()

    messages = []
    for msg in message_data:
        messages.append({"role": msg.role, "content": msg.content})

    rs_data = {
        "session_name": session_data.session_name,
        "nick_name": session_data.nick_name,
        "nature": session_data.nature,
        "messages": messages
    }

    #根据响应示例来进行响应
    return ApiResponse(code=200, message="获取会话信息成功", data=rs_data)

# 删除会话
@app.delete("/api/sessions/{session_name}",summary="删除会话",response_model=ApiResponse,description="删除指定会话，包括会话的聊天记录，伴侣设置等",tags=["会话管理"])
async def delete_session(session_name: str,session:AsyncSession = Depends(manage_session)):      #请求示例 DELETE /api/sessions/2026-05-25_10-47-15
    logger.info("删除会话start~~~，会话名：%s", session_name)

    sql = select(AiSession.id).where(AiSession.session_name == session_name)
    session_id = await session.execute(sql)
    session_id = session_id.scalars().one()

    session_del_sql = delete(AiSession).where(AiSession.session_name == session_name)
    await session.execute(session_del_sql)

    message_del_sql = delete(AiMessage).where(AiMessage.session_id == session_id)
    await session.execute(message_del_sql)

    await session.commit()

    #根据响应示例来进行返回响应
    logger.info("删除会话成功：%s", session_name)
    return ApiResponse(code=200, message="删除会话成功")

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
