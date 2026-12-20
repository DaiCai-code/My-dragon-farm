from typing import Annotated
from fastapi.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Request, Header
from app.infra.database import get_session
from .schemas import ChatRequest
from .service import ChatService

chat_router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])

def get_chat_service(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    # 1.创建ChatService
    agent = request.app.state.agent
    return ChatService(session, agent)

@chat_router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service),
):
    # 逐个把service产生的SSE事件推给前端
    async for event in service.chat_stream(user_id, request):
        yield event








