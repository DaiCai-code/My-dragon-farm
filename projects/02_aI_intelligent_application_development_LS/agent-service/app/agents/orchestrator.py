from langchain_core.messages import AIMessage, BaseMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from langgraph.types import Command

from app.agents.chitchat import chat_agent
from app.agents.intent_router import intent_router
from app.agents.schemas import InsuranceAgentState, Intent
from app.agents.insurance_advisor import init_insurance_agent
from app.core.logging import get_logger

logger = get_logger(__name__)

# 1.闲聊节点
# async def chitchat_node(state: InsuranceAgentState) -> dict:
#     response = await chitchat.handle_chitchat(state["messages"][-1].content)
#     return {"messages": [response]}

# 2.保险推荐节点
# 通过接入保险顾问Agent作为子agent来实现

# 3.理赔节点
async def claim_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("理赔工作流暂未接入。")]}


# 4.人工节点
async def human_handoff_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("已记录转人工请求，后续可接入人工客服系统。")]}


# 5.fallback节点
async def fallback_node(state: InsuranceAgentState) -> dict:
    return {"messages": [AIMessage("fallback:我还不能确定你的需求，请说明是想咨询保险、推荐方案还是办理理赔。")]}


# 6.意图识别节点
async def intent_node(
    state: InsuranceAgentState,
) -> Command[Intent]:
    """意图识别节点，后续再完善"""
    # 1.获取active_workflow，也就是上一轮会话的工作流
    previous_workflow = state.get("active_workflow", "")
    # 2.获取上轮AI消息
    previous_ai_message = find_previous_ai_message(state['messages'])
    # 3.拼接上下文
    context = f"上轮对话工作流:{previous_workflow}\n上轮对话AI回复:{previous_ai_message}"
    # 4.意图识别
    result = intent_router.route(state['messages'][-1].content, context)

    # 5.返回记录上轮工作流、本轮工作流
    return Command(
        update={
            "previous_workflow": previous_workflow,
            "active_workflow": result
        },
        goto=result,
    )


# 获取上轮的AI消息
def find_previous_ai_message(messages: list[BaseMessage]) -> str:
    """查找本轮用户消息之前最近一条可展示的AI回复"""

    for message in reversed(messages[:-1]):
        # 跳过非AIMessage
        if not isinstance(message, AIMessage):
            continue
        # 跳过工具消息
        if message.tool_calls:
            continue
        # 如果是正常AIMessage，直接返回
        if message.text:
            return message.text
    # 如果是空消息
    return ""




async def init_insurance_graph(checkpointer: AsyncPostgresSaver):
    builder = StateGraph(InsuranceAgentState)
    builder.add_node("chitchat", chat_agent)
    builder.add_node("recommendation_plan", init_insurance_agent())
    builder.add_node("claim", claim_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)
    builder.add_node("intent", intent_node)

    builder.add_edge(START,"intent")
    builder.add_edge("chitchat",END)
    builder.add_edge("recommendation_plan",END)
    builder.add_edge("claim",END)
    builder.add_edge("human_handoff",END)
    builder.add_edge("fallback",END)

    graph = builder.compile(checkpointer=checkpointer)

    logger.info("【保险顾问工作流初始化完成】")
    return graph