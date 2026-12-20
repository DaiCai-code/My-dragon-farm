from collections.abc import AsyncIterator
from fastapi.sse import ServerSentEvent
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.chat.schemas import ChatRequest
from app.modules.chat_thread.exceptions import ChatThreadNotFoundError
from app.modules.chat_thread.repository import ChatThreadRepository
from langchain_core.messages import HumanMessage, AIMessage


class ChatService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.repository = ChatThreadRepository(session)
        self.agent = agent

    # 流式回答方式
    async def chat_stream(
        self,
        user_id: int,
        request: ChatRequest,
    ) -> AsyncIterator[ServerSentEvent]:
        # 1.校验会话是否属于当前用户
        thread = await self.repository.find_chat_by_id(
            request.thread_id,
            user_id,
        )
        if thread is None:
            raise ChatThreadNotFoundError

        # 2.调用Agent
        # 2.1.消息输入
        input_msg = {
            "messages": [
                HumanMessage(content=request.message)
            ]
        }
        # 2.2.会话ID
        config = {"configurable": {"thread_id": str(request.thread_id)}}
        # 2.3.流式调用：v3流式协议要 await 拿到 Stream 对象，再迭代 response.messages
        response = await self.agent.astream_events(input_msg, config, version="v3")

        async for event in response:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.text, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")

        yield ServerSentEvent(event="done", raw_data="[DONE]")
