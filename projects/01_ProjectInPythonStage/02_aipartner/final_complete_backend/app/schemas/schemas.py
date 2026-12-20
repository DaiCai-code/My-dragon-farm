from typing import Any
from pydantic import BaseModel

#定义响应结果的类型
class ApiResponse(BaseModel):
    code:int
    message:str
    data:Any = None

#定义接收创建会话参数的类型
class CreateSessionRequest(BaseModel):
    nick_name:str
    nature:str

#定义接收chat对话请求参数类型
class ChatRequest(BaseModel):
    message:str
    nature:str
    nick_name:str
    session_name:str