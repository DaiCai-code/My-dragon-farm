import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Any, Optional
from pydantic import BaseModel

from db import get_session, init_db, close_db, Contact

# 配置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - 【%(filename)s:%(lineno)d】 - %(message)s")

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    logging.info("项目启动, 创建引擎, 初始化数据库连接池...")
    await init_db()

    yield

    logging.info("项目关闭, 销毁数据库连接池...")
    await close_db()

# 创建FastAPI实例
app = FastAPI(title="通讯录管理", description="通讯录管理系统, 支持联系人的增删改查操作。", version="1.0.0", lifespan=start_and_stop)


# ==================== Pydantic模型 ====================
#定义响应结果的类型
class ApiResponse(BaseModel):
    code:int
    message:str
    data:Any = None
#新增联系人请求参数
class ContactCreate(BaseModel):
    name: str
    phone: str
    qq: str
    address: str
    email: str
    note: str
#更新联系人请求参数
class ContactUpdate(BaseModel):
    id: int
    name: str
    phone: str
    qq: str
    address: str
    email: str
    note: str

# ==================== API接口 ====================
# 获取联系人列表接口
@app.get("/api/contacts",summary="获取联系人列表",response_model=ApiResponse,tags=["联系人"])
async def get_contacts(session:AsyncSession = Depends(get_session)):
    sql = select(Contact)
    all_contact = await session.execute(sql)
    all_contact = all_contact.scalars().all()
    all_contacts = jsonable_encoder(all_contact)

    return ApiResponse(code=200, message="查询成功", data=all_contacts)

#查询单个联系人接口
@app.get("/api/contacts/{contact_id}",summary="查询单个联系人",response_model=ApiResponse,tags=["联系人"])
async def get_contact(contact_id:int,session:AsyncSession = Depends(get_session)):

    sql = select(Contact).where(Contact.id == contact_id)
    contact = await session.execute(sql)
    contact = contact.scalars().first()

    if contact is None:
        return ApiResponse(code=404, message="联系人不存在", data=None)

    return ApiResponse(code=200, message="查询成功", data=jsonable_encoder(contact))

#新增联系人接口
@app.post("/api/contacts",summary="新增联系人",response_model=ApiResponse,tags=["联系人"])
async def create_contact(contact:ContactCreate,session:AsyncSession = Depends(get_session)):

    new_contact = Contact(name=contact.name, phone=contact.phone, qq=contact.qq, address=contact.address, email=contact.email, note=contact.note)
    session.add(new_contact)
    await session.commit()

    return ApiResponse(code=200, message="新增成功", data=None)

#更新联系人接口
@app.put("/api/contacts",summary="更新联系人",response_model=ApiResponse,tags=["联系人"])
async def update_contact(contact:ContactUpdate,session:AsyncSession = Depends(get_session)):
    sql = update(Contact).where(Contact.id == contact.id).values(name=contact.name, phone=contact.phone, qq=contact.qq, address=contact.address, email=contact.email, note=contact.note)
    await session.execute(sql)
    await session.commit()
    return ApiResponse(code=200, message="更新成功", data=None)

#删除联系人接口
@app.delete("/api/contacts/{contact_id}",summary="删除联系人",response_model=ApiResponse,tags=["联系人"])
async def delete_contact(contact_id:int,session:AsyncSession = Depends(get_session)):
    sql = delete(Contact).where(Contact.id == contact_id)
    await session.execute(sql)
    await session.commit()
    return ApiResponse(code=200, message="删除成功", data=None)


# 启动FastAPI服务
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
