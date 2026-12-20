from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field

from app.agents.schemas import Intent
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)
SYSTEM_PROMPT = """
你是保险商城智能客服的意图识别节点，请判断用户消息应该交给哪个工作流。

intent只能从以下选项中选择：
- recommendation_plan：保险产品咨询、产品条款、保险推荐、方案管理和投保咨询
- claim：报案、理赔责任、理赔材料、理赔流程和理赔进度
- human_handoff：投诉、高风险问题或用户明确要求人工服务
- chitchat：与保险业务无关的普通聊天
- fallback：无法判断用户意图
""".strip()

class IntentOutput(BaseModel):
    intent: Intent = Field(description="本轮消息应该进入的工作流")

class IntentRouter:

    def __init__(self):
        model = init_chat_model(
            model=settings.llm.chat_model,
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}},
        )
        #对模型做结构化增强,参数IntentOutput,将来模型返回的结果就一定是IntentOutput对象
        #会将返回的具体内容,封装到对象的属性中
        self.with_model = model.with_structured_output(IntentOutput)

    #如果需要分析用户的意图，直接调用该方法，该方法返回值，就是下一个要执行的节点名称
    #用户的问题，获取上一轮AI回复的内容
    def route(self,query:str,content:str):

        try:
            response = self.with_model.invoke([
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=f"用户问题：{query}，上一个节点回复内容：{content}"),
            ])

            logger.info(f"用户意图识别结果：{response}")
            return response.intent
        except Exception as e:
            logger.error(f"用户意图识别失败，默认执行回退节点:{e}")
            return "fallback"


intent_router = IntentRouter()