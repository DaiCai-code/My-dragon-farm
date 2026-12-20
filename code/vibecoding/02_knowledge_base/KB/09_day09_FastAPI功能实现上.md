# day09 FastAPI 功能实现（上）：预设加载、新建会话、AI 对话

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/CZz3wLlzNiVHNAkCTLlckUCFn7I
> 一句话主旨：用 FastAPI 的 GET/POST 路由、Pydantic 请求体模型和 JSON 文件读写，完成《AI 智能伴侣》"加载预设 → 新建会话 → 多轮对话"三个接口，并通过 Nginx 的 `/api` 反向代理打通前后端联调。

## 一、知识地图

- 1.1 环境准备
  - 1.1.1 前端环境：Nginx 解压到无中文、无空格目录，双击 `nginx.exe` 启动，端口 88（在 `conf/nginx.conf` 中配置）
  - 1.1.2 服务端环境：新建 FastAPI 项目 `ai_partner`，拷贝 `data` 目录，配置 `uvicorn.run(app, host="0.0.0.0", port=8000)`
- 1.2 交互流程：浏览器 88 端口取 `index.html` → 页面自动请求 `/api/presets` → Nginx 把 `/api` 开头请求转发到 8000 → 服务端处理后原路返回
- 2.1 预设伴侣信息加载
  - 2.1.1 分析：`GET /api/presets`，无参数，数据源 `data/companion_presets.json`
  - 2.1.2 代码实现：文件存在性判断 + `json.load` + 统一响应
- 2.2 新建会话
  - 2.2.1 分析：`POST /api/sessions`，请求体传 `nick_name`、`nature`，返回会话名
  - 2.2.2 代码实现：时间戳命名 + 建文件 + `json.dump` 写入初始结构
- 2.3 与 AI 交互
  - 2.3.1 分析：`POST /api/chat`，加载历史 + 拼系统提示词 + 调用 DeepSeek + 回写会话文件
  - 2.3.2 代码实现：消息"滚雪球"、取模型回复、保存最新一轮对话

## 二、核心考点详解

### 考点1：FastAPI 实例与项目启动

**定义**：`FastAPI` 是 Python 的 Web 框架，用 `app = FastAPI(...)` 创建一个应用实例，实例的三个元信息参数（`title`、`description`、`version`）会直接显示在自动生成的接口文档中。

**要点**：
- 创建实例：`app = FastAPI(title=..., description=..., version=...)`。
- 启动方式：`uvicorn.run(app, host="0.0.0.0", port=8000)`，`host="0.0.0.0"` 表示允许局域网/外部访问。
- 启动代码写在 `if __name__ == "__main__":` 之下，保证模块被导入时不重复启动。
- 自动接口文档：`http://localhost:8000/docs`（Swagger UI），可直接在页面上测试接口。
- 创建 FastAPI 项目时，IDE 会自动安装 `fastapi`、`uvicorn` 依赖，并生成示例代码。

**示例**：
```python
from fastapi import FastAPI

app = FastAPI(
    title="AI智能伴侣",
    description="一款基于人工智能的情感陪伴应用",
    version="1.0.0",
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**输出/结论**：服务跑在 `http://localhost:8000`，`/docs` 可看到标题、描述、版本三项信息。

### 考点2：统一响应模型 ApiResponse（response_model）

**定义**：接口返回结构统一为 `code`（业务状态码）、`message`（提示信息）、`data`（业务数据）三部分，用继承 `BaseModel` 的类描述，并通过 `response_model` 声明，让文档和校验都按这个结构走。

**要点**：
- `class ApiResponse(BaseModel)` 的三个字段：`code: int`、`message: str`、`data: Any = None`。
- `data` 类型为 `Any` 并给默认值 `None`，因此既能装列表、字典，也能装字符串。
- 路由装饰器加 `response_model=ApiResponse`，响应会被按模型序列化，Swagger 中的响应示例也随之正确。
- 业务成功用 `code=200`，业务失败用 `code=500`（注意这是**响应体里的业务码**，不是 HTTP 状态码）。
- 前端统一判断 `code` 是否为 200，即可决定渲染数据还是提示错误。

**示例**：
```python
from typing import Any
from pydantic import BaseModel

class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any = None
```

**输出/结论**：所有接口的返回都是 `{"code": ..., "message": ..., "data": ...}` 这一种形状，前端只写一套解析逻辑。

### 考点3：GET 接口与文件读取（预设加载）

**定义**：`GET` 用于查询，参数放在 URL 上；本接口无参数，直接读取 `data/companion_presets.json` 并整体返回。

**要点**：
- 装饰器：`@app.get("/api/presets", summary=..., response_model=ApiResponse, description=..., tags=["伴侣信息"])`。
- `summary` 是接口短标题，`description` 是详细说明，`tags` 用于在文档中把接口分组。
- 读文件前必须先 `os.path.exists(path)` 判断，不存在直接返回业务失败，避免抛异常。
- 读 JSON：`with open(path, "r", encoding="utf-8") as f: json.load(f)`。
- `encoding="utf-8"` 必须写，否则中文在 Windows 下容易乱码。

**示例**：
```python
import json
import os.path

@app.get("/api/presets", summary="获取伴侣预设信息",
         response_model=ApiResponse, description="获取伴侣预设信息接口", tags=["伴侣信息"])
def load_presets():
    if not os.path.exists("data/companion_presets.json"):
        return ApiResponse(code=500, message="获取伴侣预设信息失败")
    with open("data/companion_presets.json", "r", encoding="utf-8") as f:
        load_data = json.load(f)
    return ApiResponse(code=200, message="获取伴侣预设信息成功", data=load_data)
```

**输出/结论**：返回 `{"code": 200, "message": "获取伴侣预设信息成功", "data": [ {...}, {...} ]}`。

### 考点4：POST 接口与请求体模型（新建会话）

**定义**：`POST` 用于新增；前端把 JSON 放在请求体中，服务端用一个 Pydantic 模型接收，只要 JSON 的 key 与模型的属性名一致，FastAPI 就会自动解析并注入到函数参数。

**要点**：
- 请求模型：`class CreateSessionRequest(BaseModel)`，字段 `nick_name: str`、`nature: str`。
- 视图函数签名：`def create_session(request: CreateSessionRequest)`，通过 `request.nick_name` 取值。
- 前端 JSON：`{"nick_name": "小甜甜", "nature": "活泼开朗的东北姑娘..."}`。
- 字段缺失或类型不符时，FastAPI 自动返回 422 校验错误，不用自己写判空。
- 同一个路径 `/api/sessions` 上，GET 表示查列表、POST 表示新建，两者互不冲突。

**示例**：
```python
class CreateSessionRequest(BaseModel):
    nick_name: str
    nature: str

@app.post("/api/sessions", summary="新建会话",
          response_model=ApiResponse, description="新建会话接口", tags=["会话管理"])
def create_session(request: CreateSessionRequest):
    print(f"接收前端传递的参数为：{request}")
    return ApiResponse(code=200, message="创建会话成功", data="2026-05-29_15-30-00")
```

**输出/结论**：请求体按键名映射为对象属性；少传 `nature` 会被框架拦下并提示字段必填。

### 考点5：会话文件命名与 json.dump 持久化

**定义**：一个会话对应 `sessions/` 目录下的一个 JSON 文件，文件名即会话 ID；用 `datetime.now().strftime("%Y-%m-%d_%H-%M-%S")` 生成，天然可按名称倒序排列出时间顺序。

**要点**：
- 目录准备：`SESSION_DIR = "sessions"`，启动时 `if not os.path.exists(...): os.mkdir(...)`。
- 路径拼接函数：`def get_session_path(session_name): return f"{SESSION_DIR}/{session_name}.json"`，避免到处写字符串。
- 命名格式 `%Y-%m-%d_%H-%M-%S`，如 `2026-05-29_15-30-00`；用下划线连接日期与时间，避免出现空格。
- 建文件前先判断是否已存在，存在则返回失败。
- 写 JSON：`json.dump(data, f, ensure_ascii=False, indent=4)`；`ensure_ascii=False` 保证中文原样写入，`indent=4` 让文件可读。
- 初始结构四要素：`nick_name`、`nature`、`session_name`、`messages`（空列表，留给后续对话）。

**示例**：
```python
from datetime import datetime

SESSION_DIR = "sessions"
if not os.path.exists(SESSION_DIR):
    os.mkdir(SESSION_DIR)

def get_session_path(session_name):
    return f"{SESSION_DIR}/{session_name}.json"

@app.post("/api/sessions", summary="新建会话", response_model=ApiResponse,
          description="新建会话接口", tags=["会话管理"])
def create_session(request: CreateSessionRequest):
    file_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if os.path.exists(get_session_path(file_name)):
        return ApiResponse(code=500, message="创建会话失败")
    with open(get_session_path(file_name), "w", encoding="utf-8") as f:
        data = {
            "nick_name": request.nick_name,
            "nature": request.nature,
            "session_name": file_name,
            "messages": []
        }
        json.dump(data, f, ensure_ascii=False, indent=4)
    return ApiResponse(code=200, message="创建会话成功", data=file_name)
```

**输出/结论**：`sessions/2026-05-29_15-30-00.json` 生成，内容为中文未转义的缩进 JSON，`messages` 为空列表。

### 考点6：多轮对话的"滚雪球"消息构建

**定义**：大模型本身无记忆，要让 AI"记得"前文，就必须每次把**系统提示词 + 历史对话 + 本轮用户问题**作为完整 `messages` 一起发过去，模型回复后再把这一问一答追加进历史。

**要点**：
- 消息顺序固定：先 `system`，再按时间顺序排列的历史 `user`/`assistant`，最后是本次 `user`。
- `role` 三种取值：`system`（人设与规则）、`user`（用户）、`assistant`（AI 回复）。
- 系统提示词用字符串模板 + `%` 占位：`SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)`，把昵称与性格注入人设。
- 历史来自会话文件：`history_message = load_data.get("messages")`。
- 调用完成后追加两条：`{"role": "user", ...}` 与 `{"role": "assistant", "content": ai_response}`，再整体写回文件。
- 取回复：`response.choices[0].message.content`。

**示例**：
```python
history_message = load_data.get("messages")
messages = [{"role": "system",
             "content": SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)}]
for msg in history_message:      # 历史消息全量带上，实现"记忆"
    messages.append(msg)
messages.append({"role": "user", "content": request.message})

response = client.chat.completions.create(
    model="deepseek-flash",
    messages=messages,
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "disabled"}},
)
ai_response = response.choices[0].message.content

history_message.append({"role": "user", "content": request.message})
history_message.append({"role": "assistant", "content": ai_response})
load_data["messages"] = history_message
```

**输出/结论**：第一轮只有 2 条（system + user），第二轮变成 4 条，依次累加；AI 能顺着上文接话。

### 考点7：调用 DeepSeek 大模型（OpenAI SDK）

**定义**：DeepSeek 兼容 OpenAI 的接口协议，因此用 `openai` 库创建客户端，只需把 `base_url` 指向 `https://api.deepseek.com`，再把密钥从环境变量读入即可。

**要点**：
- 客户端：`client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'), base_url="https://api.deepseek.com")`。
- 密钥不写死在代码里，用 `os.environ.get()` 从环境变量取，避免泄露。
- `client.chat.completions.create(...)` 的关键参数：`model`、`messages`、`stream`。
- 非流式（`stream=False`）时，结果一次性返回，取 `choices[0].message.content`。
- 本讲义示例还带 `reasoning_effort="high"` 与 `extra_body={"thinking": {"type": "disabled"}}`，用于控制推理强度、关闭思考过程。
- 提示词模板用三引号多行字符串，把人设规则逐条列出（只回 1 条、不要场景描述、回复简短、体现性格等）。

**示例**：
```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com",
)

SYSTEM_PROMPT_TEMPLATE = """你叫 %s，现在是用户的真实伴侣，请完全代入伴侣角色。
    规则：
        1. 每次只回1条消息
        2. 禁止任何场景或状态描述性文字
        3. 匹配用户的语言
        4. 回复简短，像微信聊天一样
    伴侣性格：
        - %s
    你必须严格遵守上述规则来回复用户。
    """
```

**输出/结论**：模型按人设返回一句口语化回复，如"咋滴啦大兄弟？有啥不开心的跟姐说说，别憋着！🌸"。

### 考点8：接口四要素与联调路径

**定义**：一个接口文档必须写清"地址、请求方式、请求参数、响应参数"四要素；本项目的访问入口是前端 88 端口，不是后端 8000 端口。

**要点**：
- 地址：统一以 `/api` 开头，如 `/api/presets`、`/api/sessions`、`/api/chat`。
- 请求方式：查询用 `GET`，新增用 `POST`。
- 请求参数：GET 无参数；POST 用 JSON 请求体，键名与模型属性一致。
- 响应参数：统一 `code`/`message`/`data`。
- 代理机制：`conf/nginx.conf` 中把 `/api` 开头的请求转发到 `http://localhost:8000`，所以前端只需访问 88 端口。
- 联调顺序：先用 `/docs` 单接口自测，再打开 `http://localhost:88` 做整体联调。
- 前端访问 88 时若未指定资源，默认返回 `index.html`。

**示例**：
```
GET  /api/presets                     无参数           → data: 预设列表
POST /api/sessions   body: nick_name, nature           → data: 会话名
POST /api/chat       body: session_name, message,
                          nick_name, nature             → data: AI 回复文本
```

**输出/结论**：接口按"地址 + 方法 + 参数 + 响应"四件事描述清楚，前后端才能各写各的、一次对上。

## 三、代码模板库

### 模板1：最小可运行的 FastAPI 服务

```python
from fastapi import FastAPI

app = FastAPI(title="AI智能伴侣",
              description="一个基于大模型的智能伴侣，可以按照你的需求进行对话",
              version="1.1")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 模板2：统一响应模型 + 查询接口

```python
import json
import os.path
from typing import Any
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="AI智能伴侣", version="1.1")

class ApiResponse(BaseModel):
    code: int
    message: str
    data: Any = None

@app.get("/api/presets", summary="获取伴侣预设信息", response_model=ApiResponse,
         description="获取伴侣预设信息接口", tags=["伴侣信息"])
def load_presets():
    path = "data/companion_presets.json"
    if not os.path.exists(path):
        return ApiResponse(code=500, message="获取伴侣预设信息失败")
    with open(path, "r", encoding="utf-8") as f:
        load_data = json.load(f)
    return ApiResponse(code=200, message="获取伴侣预设信息成功", data=load_data)
```

### 模板3：POST 新增 + JSON 落盘

```python
from datetime import datetime

SESSION_DIR = "sessions"
if not os.path.exists(SESSION_DIR):
    os.mkdir(SESSION_DIR)

def get_session_path(session_name):
    return f"{SESSION_DIR}/{session_name}.json"

class CreateSessionRequest(BaseModel):
    nick_name: str
    nature: str

@app.post("/api/sessions", summary="新建会话", response_model=ApiResponse,
          description="新建会话接口", tags=["会话管理"])
def create_session(request: CreateSessionRequest):
    file_name = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    if os.path.exists(get_session_path(file_name)):
        return ApiResponse(code=500, message="创建会话失败")
    with open(get_session_path(file_name), "w", encoding="utf-8") as f:
        json.dump({
            "nick_name": request.nick_name,
            "nature": request.nature,
            "session_name": file_name,
            "messages": []
        }, f, ensure_ascii=False, indent=4)
    return ApiResponse(code=200, message="创建会话成功", data=file_name)
```

### 模板4：AI 对话接口（读历史 → 调模型 → 写回）

```python
class ChatRequest(BaseModel):
    message: str
    nature: str
    nick_name: str
    session_name: str

@app.post("/api/chat", summary="AI对话", response_model=ApiResponse,
          description="AI对话接口", tags=["AI对话"])
def chat(request: ChatRequest):
    session_path = get_session_path(request.session_name)
    if not os.path.exists(session_path):
        return ApiResponse(code=500, message="会话不存在")
    with open(session_path, "r", encoding="utf-8") as f:
        load_data = json.load(f)

    history_message = load_data.get("messages")
    messages = [{"role": "system",
                 "content": SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)}]
    for msg in history_message:
        messages.append(msg)
    messages.append({"role": "user", "content": request.message})

    response = client.chat.completions.create(
        model="deepseek-flash",
        messages=messages,
        stream=False,
    )
    ai_response = response.choices[0].message.content

    history_message.append({"role": "user", "content": request.message})
    history_message.append({"role": "assistant", "content": ai_response})
    load_data["messages"] = history_message
    with open(session_path, "w", encoding="utf-8") as f:
        json.dump(load_data, f, ensure_ascii=False, indent=4)

    return ApiResponse(code=200, message="AI对话成功", data=ai_response)
```

## 四、典型题与标准答案

### 题1（简答）
**问**：为什么前端只需访问 `http://localhost:88`，就能用上 8000 端口的后端接口？

**答**：因为前端 Nginx 的配置文件 `conf/nginx.conf` 中做了反向代理，凡是路径以 `/api` 开头的请求，都会被转发到 `http://localhost:8000` 交给 FastAPI 处理，处理结果再由 Nginx 返回给浏览器。所以前端只认 88 一个入口，不需要关心后端端口。

### 题2（简答）
**问**：`response_model=ApiResponse` 有什么作用？

**答**：它声明了该接口的响应结构，FastAPI 会按 `ApiResponse` 模型对返回值进行序列化与校验，并让 `/docs` 文档中显示正确的响应字段与示例，前端据此即可写出固定的解析逻辑。

### 题3（简答）
**问**：新建会话时，前端传来的 JSON 是如何变成 Python 对象属性的？

**答**：服务端定义了继承 `BaseModel` 的 `CreateSessionRequest`，视图函数参数标注为 `request: CreateSessionRequest`。FastAPI 会自动解析请求体 JSON，只要 key 与模型属性名一致，就映射为对象属性，函数内用 `request.nick_name`、`request.nature` 即可取值；字段缺失或类型不符时框架自动返回 422。

### 题4（代码）
**问**：写出"判断会话文件是否存在，存在则读取其中 JSON 内容"的代码。

**答**：
```python
session_path = get_session_path(request.session_name)
if not os.path.exists(session_path):
    return ApiResponse(code=500, message="会话不存在")
with open(session_path, "r", encoding="utf-8") as f:
    load_data = json.load(f)
```

### 题5（简答）
**问**：`json.dump(data, f, ensure_ascii=False, indent=4)` 中两个参数各起什么作用？如果不写 `ensure_ascii=False` 会怎样？

**答**：`ensure_ascii=False` 让中文按原字符写入文件，而不是转成 `\uXXXX` 转义序列；`indent=4` 让 JSON 按 4 个空格缩进换行，便于人工查看。不写 `ensure_ascii=False` 时中文会变成一堆 Unicode 转义码，文件难以阅读。

### 题6（简答）
**问**：为什么每次调用大模型都要把历史消息一起传过去？只传本次问题会怎样？

**答**：大模型接口本身是无状态的，不会记住上一次请求。只传本次问题时，模型看不到上下文，会把每句话当作全新的对话，出现"失忆"、答非所问。因此必须把系统提示词、历史 `user`/`assistant` 消息和本轮问题按顺序拼成完整 `messages` 发送，才能实现会话记忆，这就是"滚雪球"。

### 题7（代码）
**问**：写出 `messages` 列表的构建过程（系统提示词 + 历史 + 本次问题）。

**答**：
```python
history_message = load_data.get("messages")
messages = [{"role": "system",
             "content": SYSTEM_PROMPT_TEMPLATE % (request.nick_name, request.nature)}]
for msg in history_message:
    messages.append(msg)
messages.append({"role": "user", "content": request.message})
```

### 题8（简答）
**问**：会话文件为什么用 `%Y-%m-%d_%H-%M-%S` 命名？这样命名带来什么好处？

**答**：该格式把年月日与时时分秒按"从大到小"排列，且用固定宽度的数字与分隔符拼接，因此文件名的**字符串顺序**与**创建时间顺序**完全一致。后续加载会话列表时，只需对文件名做一次倒序排序，就能把最新会话排在最前面，不需要额外记录时间字段。

### 题9（简答）
**问**：`host="0.0.0.0"` 与 `host="127.0.0.1"` 有什么区别？

**答**：`127.0.0.1` 只监听本机回环地址，只能本机访问；`0.0.0.0` 监听所有网卡地址，同一局域网内的其他设备也能访问该服务。

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 用 `open()` 读文件时不写 `encoding="utf-8"` | 读写 JSON 一律显式指定 `encoding="utf-8"`，避免中文乱码 |
| 读文件前不判断存在性，文件缺失直接抛异常 | 先 `os.path.exists(path)`，不存在则返回 `code=500` 的业务失败 |
| 把 `code=500` 当成 HTTP 状态码 | 它是响应体里的业务状态码；HTTP 状态码由框架决定 |
| 新建会话时忘记建 `sessions` 目录 | 程序启动时先判断并 `os.mkdir(SESSION_DIR)` |
| `json.dump` 不加 `ensure_ascii=False` | 中文会写成 `\uXXXX`，必须加该参数 |
| 调用模型时不传历史消息 | 必须拼 `system + 历史 + 本次 user`，否则 AI 无记忆 |
| 取模型回复写成 `response.message` | 正确路径是 `response.choices[0].message.content` |
| 把 API Key 硬编码在代码里 | 用 `os.environ.get('DEEPSEEK_API_KEY')` 从环境变量读取 |
| 直接访问 8000 端口当项目首页 | 完整项目入口是前端 `http://localhost:88`，后端只提供 `/api` 接口 |
| 会话名用空格或中文 | 用 `%Y-%m-%d_%H-%M-%S` 生成，保证可排序、可作文件名 |
| `sort()` 写成升序导致最新会话在最后 | 加载列表时用 `sort(reverse=True)` 倒序 |

## 六、一句话记忆卡

- FastAPI 实例：`app = FastAPI(title, description, version)`，`uvicorn.run(app, host="0.0.0.0", port=8000)` 启动。
- 统一响应：`code` + `message` + `data`，`data: Any = None` 才能装任意类型。
- GET 查询：参数在 URL；POST 新增：参数在请求体，用 `BaseModel` 接。
- 请求体映射：JSON 的 key 与模型属性名一致，自动注入，类型不符返回 422。
- 读 JSON：`os.path.exists` 判断 + `json.load`。
- 写 JSON：`json.dump(..., ensure_ascii=False, indent=4)`。
- 会话命名：`datetime.now().strftime("%Y-%m-%d_%H-%M-%S")`，名称即时间序。
- 会话记忆：`messages = [system] + 历史 + [本次 user]`，回复后追加 `assistant` 并回写文件。
- 取模型结果：`response.choices[0].message.content`。
- 前后端联调：前端 88，后端 8000，`/api` 前缀由 Nginx 反向代理转发。
