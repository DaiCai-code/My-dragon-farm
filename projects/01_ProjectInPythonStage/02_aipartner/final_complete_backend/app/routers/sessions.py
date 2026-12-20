from fastapi import Depends, APIRouter
from datetime import datetime
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import manage_session
from app.db.models import AiSession, AiMessage
from app.schemas.schemas import ApiResponse, CreateSessionRequest
import logging

session_router = APIRouter(prefix="/api", tags=["会话管理"])

#定义一个新建会话的接口
@session_router.post("/sessions",summary="新建会话",response_model=ApiResponse,description="新建会话接口")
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

#加载会话列表
@session_router.get("/sessions",summary="加载会话列表",response_model=ApiResponse,description="获取所有会话列表，按时间降序排列（最新的会话在最前面）")
async def get_sessions(session:AsyncSession = Depends(manage_session)):
    logging.info("加载会话列表start~~~")
    # 需求： 从会话表中查询每一条数据的会话名称给前端响应

    # 2. 构建查询语句
    sql = select(AiSession.session_name).order_by(AiSession.create_time.desc())
    # 3. 执行sql
    session_names = await session.execute(sql)
    session_names = session_names.scalars().all()

    return ApiResponse(code=200, message="加载会话列表成功", data=session_names)

# 加载指定会话
@session_router.get("/sessions/{session_name}",summary="加载指定会话",response_model=ApiResponse,description="获取指定会话的详细信息，包括聊天记录，伴侣设置等")
async def get_session(session_name: str,session:AsyncSession = Depends(manage_session)):     # 请求示例：/api/sessions/2026-05-25_10-47-15
    logging.info("加载指定会话start~~~，会话名：%s", session_name)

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
@session_router.delete("/sessions/{session_name}",summary="删除会话",response_model=ApiResponse,description="删除指定会话，包括会话的聊天记录，伴侣设置等")
async def delete_session(session_name: str,session:AsyncSession = Depends(manage_session)):      #请求示例 DELETE /api/sessions/2026-05-25_10-47-15
    logging.info("删除会话start~~~，会话名：%s", session_name)

    sql = select(AiSession.id).where(AiSession.session_name == session_name)
    session_id = await session.execute(sql)
    session_id = session_id.scalars().one()

    session_del_sql = delete(AiSession).where(AiSession.session_name == session_name)
    await session.execute(session_del_sql)

    message_del_sql = delete(AiMessage).where(AiMessage.session_id == session_id)
    await session.execute(message_del_sql)

    await session.commit()

    #根据响应示例来进行返回响应
    logging.info("删除会话成功：%s", session_name)
    return ApiResponse(code=200, message="删除会话成功")