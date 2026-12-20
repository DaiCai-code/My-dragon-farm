from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langgraph.constants import START,END
from langgraph.graph import StateGraph

from app.agents.schemas import ChitChatState
from app.core.logging import get_logger
from app.core.config import settings


logger = get_logger(__name__)
SYSTEM_MESSAGE = """
你是保险智能客服，负责处理与保险业务无关的普通聊天。

要求：
1. 回复友好、自然，最多两句话。
2. 不假装有个人经历、情感、实时信息或外部能力。
3. 不回答医疗、法律、投资等高风险专业建议。
4. 每次回复都自然引导用户回到保险产品、投保或理赔业务。
5. 超出能力范围时，如实说明无法提供。
""".strip()

class ChitchatAgent:
    #初始化模型：使用模型的能力对话
    def __init__(self):
        self.model = init_chat_model(
            model="deepseek-flash",
            api_key=settings.llm.api_key,
            extra_body={"thinking":{"type":"disabled"}}
        )
    #根据用户的问题，和用户对话
    def chit_chat(self,state:ChitChatState):
        try:

            #进入闲聊节点后，获取聊天的次数，如果第一次则从1开始
            count = state.get("chit_chat_count",1)
            #如果上一次执行的节点不是聊天节点，而是其他业务节点，可以让闲聊的次数从1开始记录
            if state.get("previous_workflow") != "chitchat":
                count = 1
            #如果连续聊天的次数超过3次，不再调用模型，直接返回固定结果
            if count > 3:
                return {"messages":[AIMessage(content="我是您的专业保险顾问助手，请您提出与保险相关的问题。")]}

            #调用模型，将用户的问题及系统提示词发送
            #模型返回的结果是：AIMessage对象
            response = self.model.invoke([
                SystemMessage(content=SYSTEM_MESSAGE),
                *state.get("messages")
            ])
            #将模型响应的对象消息 返回
            return {"messages":[response],"chit_chat_count":count+1}
        except Exception as e:
            logger.error(f"闲聊节点执行失败，失败原因为：{e}")
            return {"messages": [AIMessage(content="抱歉，我无法提供帮助。")]}


    #构建聊天子图
    def build_chat_agent(self):
        graph_builder = StateGraph(ChitChatState)
        graph_builder.add_node("chitchat", self.chit_chat)

        graph_builder.add_edge(START, "chitchat")
        graph_builder.add_edge("chitchat", END)

        chit_chat_agent = graph_builder.compile(checkpointer=True)

        return chit_chat_agent


chat_agent = ChitchatAgent().build_chat_agent()