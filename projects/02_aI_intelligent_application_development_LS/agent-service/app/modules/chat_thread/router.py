from typing import Annotated
from fastapi import APIRouter,Depends,Header,Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from app.infra.database import get_session
from .schemas import *
from .service import ChatThreadService
from uuid import UUID
from fastapi import Response, status
router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理的接口"])

logger = get_logger(__name__)

def get_service(request:Request,session: AsyncSession = Depends(get_session)):
    agent = request.app.state.agent
    service = ChatThreadService(session, agent)
    return service


# 创建会话
@router.post("", response_model=ChatThreadResponse)
async def create_chat_thread(
        request: ChatThreadCreate,
        user_id: Annotated[int, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """创建会话"""
    logger.info("接收创建会话请求", user_id=user_id, title=request.title)
    thread = await service.add(user_id, request.title)
    logger.info("创建会话请求处理完成", thread_id=thread.id, user_id=user_id)
    return thread

# 查询当前用户的会话列表
@router.get("", response_model=list[ChatThreadResponse])
async def list_chat_threads(
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
):
    """查询当前用户的会话列表"""
    logger.info("接收会话列表查询请求", user_id=user_id)
    threads = await service.list_by_user(user_id)
    logger.info("会话列表查询请求处理完成", user_id=user_id, count=len(threads))
    return threads

# 查询指定会话的历史消息（路径与前端 /chat-threads/{id}/messages 保持一致）
@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_thread_by_id(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
):
    """查询指定会话的历史消息"""
    logger.info("接收会话历史查询请求", thread_id=thread_id, user_id=user_id)
    history = await service.get_chat_thread_by_id(thread_id, user_id)
    logger.info(
        "会话历史查询请求处理完成",
        thread_id=thread_id,
        user_id=user_id,
        count=len(history.messages),
    )
    return history


# 重命名会话
@router.patch("/{thread_id}", response_model=ChatThreadResponse)
async def rename(
    thread_id: UUID,
    request: ChatThreadCreate,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
):
    """重命名会话"""
    logger.info("接收会话重命名请求", thread_id=thread_id, user_id=user_id, title=request.title)
    thread = await service.rename(thread_id, user_id, request.title)
    logger.info("会话重命名请求处理完成", thread_id=thread_id, user_id=user_id)
    return thread

# 删除指定会话
@router.delete(
    "/{thread_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_chat_thread(
    thread_id: UUID,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
) -> Response:
    """删除指定会话"""

    logger.info("接收会话删除请求", thread_id=thread_id, user_id=user_id)
    await service.delete(thread_id, user_id)
    logger.info("会话删除请求处理完成", thread_id=thread_id, user_id=user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
