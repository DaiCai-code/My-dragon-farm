from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.logging import get_logger
from .models import ChatThread
from uuid import UUID

logger = get_logger(__name__)


class ChatThreadRepository:

    def __init__(self, session:AsyncSession):
        self.session = session

    # 添加会话
    def add(self, chat_thread: ChatThread):
        logger.debug("新增会话对象", user_id=chat_thread.user_id, title=chat_thread.title)
        self.session.add(chat_thread)

    # 获取会话列表
    async def get_chat_threads(self, user_id: int):
        logger.debug("查询用户会话列表", user_id=user_id)
        threads = await self.session.execute(
            select(ChatThread).
            where(ChatThread.user_id == user_id).
            order_by(ChatThread.updated_at.desc())
        )
        thread_list = threads.scalars().all()
        logger.debug("用户会话列表查询完成", user_id=user_id, count=len(thread_list))
        return thread_list

    #根据会话id和用户id，查询会话
    async def find_chat_by_id(self,
            thread_id: UUID,
            user_id: int,
    ) -> ChatThread | None:
        logger.debug("按id查询会话", thread_id=thread_id, user_id=user_id)
        sql = select(ChatThread).where(ChatThread.id == thread_id,ChatThread.user_id == user_id)
        result = await self.session.execute(sql)
        thread = result.scalars().first()
        if thread is None:
            logger.debug("会话不存在或不属于当前用户", thread_id=thread_id, user_id=user_id)
        return thread

    #根据会话id和用户id，删除会话
    async def delete(self, thread: ChatThread) -> None:
        logger.debug("删除会话对象", thread_id=thread.id, user_id=thread.user_id)
        await self.session.delete(thread)
