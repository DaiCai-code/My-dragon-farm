from fastapi import Depends, APIRouter
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import manage_session
from app.db.models import AiPreset
from app.schemas.schemas import ApiResponse
import logging

preset_router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

#开发一个获取伴侣预设信息的接口
@preset_router.get("/presets",summary="获取伴侣预设信息",response_model=ApiResponse,description="获取伴侣预设信息接口")
async def load_presets(session:AsyncSession = Depends(manage_session)):
    logging.info("获取伴侣预设信息start~~~")

    sql1 = select(AiPreset).order_by(AiPreset.sort_order)
    load_data = await session.execute(sql1)
    load_data = load_data.scalars().all()
    result = jsonable_encoder(load_data)

    return ApiResponse(code=200,message="获取伴侣预设信息成功",data=result)