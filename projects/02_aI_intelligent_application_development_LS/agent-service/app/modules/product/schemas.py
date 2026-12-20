from decimal import Decimal
from pydantic import BaseModel, field_validator


class ProductResponse(BaseModel):
    """保险产品响应结果"""
    #model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    clause_name: str #条款信息
    category: str #险种分类:医疗、重疾、意外或寿险
    insurer: str #承保保险公司
    image_url: str#产品展示图片地址
    description: str # 产品简介
    min_premium: Decimal | None #最低年缴保费
    max_premium: Decimal | None #最高年缴保费
    target_group: str | None #适用人群说明
    highlights: list[str] #产品亮点
    status: str #产品状态