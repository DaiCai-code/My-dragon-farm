from typing import Literal, NotRequired
from langgraph.graph import MessagesState

# 路由意图常量
Intent = Literal[
    "chitchat",
    "recommendation_plan",
    "claim",
    "human_handoff",
    "fallback",
]


class InsuranceAgentState(MessagesState):
    """保险顾问主Graph状态"""
    # messages
    previous_workflow: NotRequired[Intent]
    active_workflow: NotRequired[Intent]

# 如果子图和父图想要实现某些数据的共享, 需要在各自的state中定义相同的属性
# 子图的state直接继承父图的state, 将来子图就可以直接使用父图中的数据
class ChitChatState(InsuranceAgentState):
    chit_chat_count:int #定义一个count记录闲聊的次数

