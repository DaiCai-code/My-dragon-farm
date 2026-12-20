from fastapi import Depends, APIRouter
from datetime import datetime
from sqlalchemy import select,update
from sqlalchemy.ext.asyncio import AsyncSession
from app.ai.config import SYSTEM_PROMPT_TEMPLATE, client
from app.db.database import manage_session
from app.db.models import AiSession, AiMessage
from app.schemas.schemas import ApiResponse, ChatRequest
import logging


chat_router = APIRouter(prefix="/api", tags=["AI对话"])

#AI对话接口
@chat_router.post("/chat",summary="AI对话",response_model=ApiResponse,description="AI对话接口")
async def chat(request:ChatRequest,session:AsyncSession = Depends(manage_session)):
    logging.info("AI对话start~~~")
    logging.info("接收前端传递的参数为：%s", request)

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
    logging.info("调用大模型完成")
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