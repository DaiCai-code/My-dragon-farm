from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.logging import get_logger
from .exceptions import ChatThreadNotFoundError
from .repository import ChatThreadRepository
from .models import ChatThread
from langgraph.graph.state import CompiledStateGraph
from uuid import UUID
from langchain_core.messages import AIMessage, HumanMessage
from app.modules.chat_thread.schemas import (
    ChatHistoryResponse,
    ChatMessageResponse,
)

logger = get_logger(__name__)


class ChatThreadService:

    def __init__(self, session: AsyncSession,agent: CompiledStateGraph):
        self.session = session
        self.repository = ChatThreadRepository(self.session)
        self.agent = agent

    # 创建会话
    async def add(self, user_id: int , title: str):
        logger.info("创建会话", user_id=user_id, title=title)
        # 用上下文管理，开启事务，运行完成，自动commit，出现异常，自动rollback
        async with self.session.begin():
            # 创建对象，对象 映射 到数据库 一条数据
            chat_thread = ChatThread(user_id = user_id, title = title)
            # 新增对象，就是插入一条数据
            self.repository.add(chat_thread)

        # async with 退出时已 commit，此时才能拿到数据库生成的 id
        logger.info("会话创建成功", thread_id=chat_thread.id, user_id=user_id)
        return chat_thread

    # 查询当前用户的会话列表
    async def list_by_user(self, user_id: int) -> list[ChatThread]:
        logger.info("查询会话列表", user_id=user_id)
        threads = await self.repository.get_chat_threads(user_id)
        if not threads:
            logger.warning("当前用户暂无会话", user_id=user_id)
        logger.info("会话列表查询完成", user_id=user_id, count=len(threads))
        return threads


    # 根据会话id和用户id，重命名会话
    async def rename(self, thread_id, user_id, title):
        logger.info("重命名会话", thread_id=thread_id, user_id=user_id, title=title)
        async with self.session.begin():
            # 1.根据thread_id和user_id查询，判断是否匹配
            thread = await self.repository.find_chat_by_id(thread_id, user_id)
            if thread is None:
                # 为None，说明不存在，或者不属于当前用户，抛出异常
                # raise: 就是指扔出去一个异常，代码会立刻终止，结束运行，把异常扔给调用者
                logger.warning(
                    "会话不存在或不属于当前用户，重命名失败",
                    thread_id=thread_id,
                    user_id=user_id,
                )
                raise ChatThreadNotFoundError()

            # 2.查询后直接修改字段，触发数据库更新
            thread.title = title
            thread.updated_at = datetime.now()

        logger.info("会话重命名成功", thread_id=thread_id, user_id=user_id)
        return thread

    # 根据会话id和用户id，删除会话
    async def delete(
            self,
            thread_id: UUID,
            user_id: int,
    ) -> None:
        logger.info("删除会话", thread_id=thread_id, user_id=user_id)
        async with self.session.begin():
            thread = await self.repository.find_chat_by_id(thread_id, user_id)
            if thread is None:
                logger.warning(
                    "会话不存在或不属于当前用户，删除失败",
                    thread_id=thread_id,
                    user_id=user_id,
                )
                raise ChatThreadNotFoundError()

            await self.repository.delete(thread)

            # 删除Checkpointer中的会话状态
            await self.agent.checkpointer.adelete_thread(str(thread_id))

        logger.info("会话删除成功", thread_id=thread_id, user_id=user_id)

    # 获取指定会话
    async def get_chat_thread_by_id(self, thread_id, user_id):

        chat_thread = await self.repository.find_chat_by_id(thread_id, user_id)
        if not chat_thread:
            raise ChatThreadNotFoundError()

        # 如果会话存在
        # 调用agent提供的方法获取该会话中的最新快照，最新快照中包含完整的消息
        # 注意：checkpointer 里的 thread_id 统一用字符串，与 chat_stream 写入时保持一致
        config = {"configurable": {"thread_id": str(thread_id)}}
        snapshot = await self.agent.aget_state(config)  # type: ignore

        messages = []
        for msg in snapshot.values.get("messages", []):
            # msg 是一个个消息对象， 如果这个对象是HumanMessage类型，表示用户角色
            #                   如果这个对象是AIMessage类型，表示AI角色
            if isinstance(msg, HumanMessage):
                messages.append(ChatMessageResponse(role="user", content=msg.text))   # 这个text是langchain提供的快捷方法
            if isinstance(msg, AIMessage):
                messages.append(ChatMessageResponse(role="assistant", content=msg.text))

        # 将获取到的消息内容，封装为前端需要的格式响应
        return ChatHistoryResponse(thread_id=thread_id, messages=messages)
