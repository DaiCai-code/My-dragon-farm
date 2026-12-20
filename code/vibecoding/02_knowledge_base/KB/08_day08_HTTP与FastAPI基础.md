# day08 HTTP 协议与 FastAPI 基础

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/KNs2wyRRSiVU2BkgMn3chDYtn6d
> 一句话主旨：先搞懂"IP/域名/端口定位服务、HTTP 报文规定对话格式"，再用同一套 HTTP 规则调用 DeepSeek 大模型，最后用 FastAPI + Pydantic 把这些能力封装成可被前端调用的 API 接口。

## 一、知识地图

- 前言：Web 应用三部分——前端（HTML 结构 / CSS 表现 / JavaScript 动作）、服务端（Django / Flask / **FastAPI**）、数据库（MySQL）；技术栈还包括 HTTP 协议与 DeepSeek 大模型
- 1.1 网络基础知识
  - 1.1.1 IP：设备在互联网中的唯一身份证，IPv4 / IPv6，`127.0.0.1` 本机回环
  - 1.1.2 域名：用字母代替 IP，靠 DNS 做域名→IP 映射，`localhost` 即本机
  - 1.1.3 端口：标识设备上运行的程序，0~65535，HTTP 默认 80、HTTPS 默认 443
- 1.2 HTTP 协议
  - 1.2.1 介绍：超文本传输协议，规定客户端与服务器的数据传输规则
  - 1.2.2 请求数据格式：请求行 / 请求头 / 请求体；GET 与 POST 的区别
  - 1.2.3 响应数据格式：响应行 / 响应头 / 响应体；常见状态码
- 2.1 Apifox 调用测试：接口三要素（URL、方法、请求头）+ 请求体
  - 2.1.2 调用测试：`model` / `messages` / `thinking` / `reasoning_effort` / `stream`
  - 2.1.3 会话记忆：上下文拼接（Full Context）及其优化
- 2.2 代码调用测试：`openai` 库 + 环境变量 `DEEPSEEK_API_KEY`
- 3.1 FastAPI 入门：`FastAPI()` 实例 + `@app.get` 装饰器 + `uvicorn.run`
- 3.2 Pydantic 模型
  - 3.2.1 `BaseModel` 定义模型、类型校验、默认值
  - 3.2.2 Swagger 接口文档：`/docs`、`title` / `summary` / `response_model` / `tags`
- 3.3 异步编程
  - 3.3.1 同步与异步：阻塞/串行 vs 非阻塞/并发
  - 3.3.2 进程 / 线程 / 协程
  - 3.3.3 `async` / `await` / 事件循环 / `asyncio.gather`

## 二、核心考点详解

### 考点1：IP 地址

**定义**：IP 地址是设备在互联网中的**唯一身份证**，核心作用是定位网络中设备的位置，每台联网设备都有专属且不重复的 IP。

**要点**：
- IPv4：由 32 位二进制组成，日常写成十进制四段格式，如 `132.12.86.125`；每段取值范围 0~255，四段组合成完整地址。
- IPv6：由 128 位二进制组成，设计目的是解决 IPv4 地址资源不足的问题；日常开发和上网仍以 IPv4 为主。
- 特殊地址 `127.0.0.1`：本地回环地址（本机地址），代表当前电脑自身，本地开发调试高频使用。
- 本机域名 `localhost` 与 `127.0.0.1` 作用完全一致，都能访问本机服务。

**输出/结论**：面试一句话——"IP 负责在网络中唯一找到一台设备，`127.0.0.1` / `localhost` 特指本机"。

### 考点2：域名与 DNS

**定义**：域名（Domain Name）是由一串用点分隔的英文字母组成的地址，用来替代难以记忆的 IP。

**要点**：
- 设计动机：IP 地址是数字，不便于记忆，因此设计域名，并通过 **DNS（域名解析服务器）** 完成域名与 IP 的相互映射。
- 访问流程（输入 `www.baidu.com` 回车）：
  1. 先访问 DNS，DNS 中记录域名与 IP 的对应关系，查到对应 IP（如 `110.242.69.21`）；
  2. 再根据 IP 找到对应服务器，访问其中的服务。
- 域名只解决"好记"，真正用于路由定位的仍然是 IP。
- `localhost` 是本机域名，作用等同 `127.0.0.1`。

**输出/结论**：域名是"给人看的名字"，DNS 是"名字→号码"的翻译官，IP 才是网络真正认的地址。

### 考点3：端口

**定义**：端口号（Port）是整数，取值范围 0~65535，用于标识计算机设备中**正在运行的程序**。

**要点**：
- IP 定位到"哪台设备"，端口定位到"设备上的哪个程序"。
- 每个程序启动运行后都会占用一个端口。
- HTTP 协议默认端口 **80**；HTTPS 协议默认端口 **443**。
- 浏览器地址栏只输入域名不写端口时，就是走了默认端口，所以能直接访问到 Web 服务。

**输出/结论**：`http://localhost:8000/users` 中 `localhost` 是主机、`8000` 是端口、`/users` 是资源路径。

### 考点4：HTTP 协议概念

**定义**：HTTP（Hyper Text Transfer Protocol，超文本传输协议）规定了**客户端和服务器之间数据传输的规则**。

**要点**：
- 只有请求和响应都遵循统一规则，服务端才能读懂客户端发来的请求，客户端才能解析服务端返回的结果。
- 一次交互 = 一个**请求**（浏览器 → 服务器）+ 一个**响应**（服务器 → 浏览器）。
- 请求报文由 **请求行、请求头、请求体** 三部分组成；响应报文由 **响应行、响应头、响应体** 三部分组成。
- HTTP 是**无状态**协议：协议本身不记忆上一次请求，所以要在请求头/响应头里携带身份与偏好信息（如 Cookie、User-Agent）。

**输出/结论**：HTTP 就是"客户端和服务器约定好的说话格式"，格式对了才能互相听懂。

### 考点5：请求报文格式（请求行 / 请求头 / 请求体）

**定义**：浏览器把数据按请求格式发送给服务器，报文分三部分。

**要点**：
- **请求行**：报文第一行，包含请求方式、请求的资源路径、协议版本。
  - 请求方式：常见 GET、POST。
  - **GET**：请求参数拼在请求行 URL 中，没有请求体，形式为 `?key=value&key=value`，如 `/api/courses?name=Python&status=1`（`name`、`status` 是参数名，`Python`、`1` 是参数值）；参数大小在浏览器中**有限制**。
  - **POST**：请求参数放在**请求体**中，大小**没有限制**。
  - 资源路径：如 `/api/courses`，不含协议、IP、端口，这部分也叫 **URI（统一资源标识符）**。
- **请求头**：从第二行开始，格式 `key: value`，用于携带浏览器自身信息和期望的响应形式（因为 HTTP 无状态）。
- **请求体**：存储请求参数；GET 不需要请求体。
- **请求头与请求体之间有一个空行**，作用是标记请求头结束。

**示例（GET 请求报文）**：
```http
GET /api/courses?name=Python&status=1 HTTP/1.1
Host: localhost:8000
User-Agent: Mozilla/5.0 (Windows NT 10.0) Chrome/79
Accept: */*
Accept-Language: zh-CN
Accept-Encoding: gzip, deflate

```

**示例（POST 请求报文）**：
```http
POST /chat/completions HTTP/1.1
Host: api.deepseek.com
Content-Type: application/json
Content-Length: 132
Authorization: Bearer sk-xxxxxxxx

{"model":"deepseek-v4-pro","messages":[{"role":"user","content":"Hello!"}]}
```

**输出/结论**：GET 的参数在 URL 里、没有请求体；POST 的参数在请求体里、长度不受限。这是两者最本质的区别。

### 考点6：常见请求头

**定义**：请求头是 `key: value` 形式的附加信息，帮助服务器判断"你是谁、你想要什么"。

**要点**：

| 请求头 | 含义 |
|---|---|
| `Host` | 请求的主机名 |
| `User-Agent` | 浏览器版本，如 `Mozilla/5.0 ... Chrome/79` |
| `Accept` | 浏览器能接收的资源类型，如 `text/*`、`image/*`、`*/*`（表示所有） |
| `Accept-Language` | 浏览器偏好的语言，服务器可据此返回不同语言页面 |
| `Accept-Encoding` | 浏览器支持的压缩类型，如 `gzip`、`deflate` |
| `Content-Type` | 请求体的数据类型（如 `application/json`） |
| `Content-Length` | 请求体的大小（单位：字节） |
| `Authorization` | 身份凭证，调用大模型时格式为 `Bearer ${API_KEY}` |

**输出/结论**：调用 DeepSeek 时必须给的两个头是 `Content-Type: application/json` 和 `Authorization: Bearer ${DEEPSEEK_API_KEY}`。

### 考点7：响应报文格式与常见状态码

**定义**：服务器把数据按响应格式返回给浏览器，报文分三部分。

**要点**：
- **响应行**：第一行，由「协议及版本 + 响应状态码 + 状态码描述」组成，如 `HTTP/1.1 200 OK`。
- **响应头**：第二行开始，`key: value` 形式，描述响应内容的类型、长度、缓存策略等。
- **响应体**：最后一部分，存放真正的响应数据（HTML、JSON、图片等）。
- **响应头与响应体之间有一个空行**，用于标记响应头结束。
- 常见状态码：
  - **200**：客户端请求成功
  - **400**：请求参数错误
  - **404**：请求资源不存在（URL 输入有误，或网站资源被删除）
  - **500**：服务器发生了不可预期的错误

**示例（响应报文）**：
```http
HTTP/1.1 200 OK
Content-Type: application/json;charset=UTF-8
Content-Length: 46
Cache-Control: max-age=300

[{"id":1001,"name":"Alice"},{"id":1002,"name":"Bob"}]
```

**输出/结论**：看状态码即可粗判问题归属——200 正常、400 是我方参数错、404 是地址错、500 是服务端代码错。

### 考点8：常见响应头

**定义**：响应头用于告诉客户端"这份响应是什么、多长、怎么缓存、要不要存 Cookie"。

**要点**：

| 响应头 | 含义 |
|---|---|
| `Content-Type` | 响应内容的类型，如 `text/html`、`image/jpeg`、`application/json` |
| `Content-Length` | 响应内容的长度（字节数） |
| `Content-Encoding` | 响应使用的压缩算法，如 `gzip` |
| `Cache-Control` | 指示客户端如何缓存，如 `max-age=300` 表示最多缓存 300 秒 |
| `Set-Cookie` | 告诉浏览器为当前页面所在的域设置 Cookie |

**输出/结论**：`Content-Type` 决定浏览器怎么解析响应体，`Set-Cookie` 是服务端"下发身份凭证"的通道。

### 考点9：DeepSeek API 的接口三要素

**定义**：调用大模型就是"按 HTTP 规则向指定 URL 发一个 POST 请求"，接口信息由 URL、请求方式、请求头、请求体构成。

**要点**：
- 官方文档：https://api-docs.deepseek.com/zh-cn/
- **URL**：`https://api.deepseek.com/chat/completions`
- **方式**：`POST`
- **请求头**：
  - `Content-Type: application/json`
  - `Authorization: Bearer ${DEEPSEEK_API_KEY}`
- **请求体**（JSON）：

```json
{
    "model": "deepseek-v4-pro",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ],
    "thinking": {"type": "enabled"},
    "reasoning_effort": "high",
    "stream": false
}
```

**输出/结论**：接口三要素记法——"往哪个地址（URL）、用什么方式（POST）、带什么凭证（Authorization）"，缺一不可；`Authorization` 的 `Bearer ` 前缀不能省。

### 考点10：请求体核心参数（model / messages / role）

**定义**：`messages` 是与大模型交互的消息列表，列表里一条条消息按 `role` 区分角色。

**要点**：

| 参数 | 含义 |
|---|---|
| `model` | 使用的模型名。`deepseek-v4-pro`：全能旗舰版，更聪明更强大；`deepseek-v4-flash`：极速轻量版，更快更便宜 |
| `messages` | 消息列表，每项含 `role` 和 `content` |
| `thinking` | 思考模式开关：`{"type": "enabled"}` 开启，`disabled` 关闭 |
| `reasoning_effort` | 推理强度，普通请求默认 `high`，复杂 Agent 类请求自动设为 `max` |
| `stream` | 是否流式输出，`true` 流式、`false` 非流式 |

- 三种 `role`：
  - **system**：系统提示词，给大模型设定人设、角色；
  - **user**：用户提示词，用户发给大模型的消息；
  - **assistant**：大模型返回的消息。
- **只有 `model` 和 `messages` 是必填**，其余都是可选参数。
- 默认开启思考模式，响应中的 `reasoning_content` 就是思考过程；不想要思考过程就把 `thinking` 设为 `disabled`。

**示例**：
```json
{
    "model": "deepseek-v4-pro",
    "messages": [
      {"role": "system", "content": "你是一名温柔可爱的AI助理"},
      {"role": "user", "content": "你是谁?"}
    ]
}
```

**输出/结论**：只传必填参数也能正常返回；想省 Token 关思考，想边生成边展示把 `stream` 设为 `true`。

### 考点11：会话记忆原理（上下文拼接）

**定义**：DeepSeek 这类大模型**本身没有记忆能力**，服务端不保存用户请求的上下文；要实现会话记忆，必须在每次请求时把**之前所有对话历史拼接后**一起发送。

**要点**：
- 行业名称：上下文拼接（Full Context），是绝大多数标准 OpenAI 格式接口（DeepSeek、通义、文心、讯飞等）通用的原生方案。
- 拼接顺序：`system` → `user`(第1轮) → `assistant`(第1轮回复) → `user`(第2轮) → … → `user`(本轮提问)。
- 优点：不需要额外组件（数据库、向量库、缓存），全平台兼容，效果稳定。
- 缺点：上下文无限膨胀（耗 Token）、受模型最大 Token 限制、长对话冗余。
- 三种优化方案：
  1. **滑动窗口 / 截断历史**：只保留最近 N 轮对话，超出删掉最早记录，控制 Token 总量；
  2. **压缩上下文**：把早期对话总结成一段简短文本替换原始长历史；
  3. **RAG 检索增强**：结合向量数据库，只把与当前问题相关的历史喂给模型，适合长对话、长文档。

**示例（第二次请求的 messages）**：
```json
"messages": [
   { "role": "system", "content": "你是一名可爱的AI助手, 你的名字叫小甜甜" },
   { "role": "user", "content": "12个苹果,3个人怎么均分?" },
   { "role": "assistant", "content": "嘻嘻，12个苹果分给3个人，每个人可以分到 **4个苹果** 哦～" },
   { "role": "user", "content": "那2个人呢?" }
]
```

**输出/结论**：模型之所以能回答"那2个人呢"，不是因为它记住了，而是因为"12 个苹果"这个前提被重新塞进了 `messages`。

### 考点12：用 Python 代码调用 DeepSeek

**定义**：借助 `openai` 第三方库（DeepSeek 兼容 OpenAI 接口格式）发起请求。

**要点**：
- 安装：`pip install openai` 或 `uv add openai`；指定版本 `uv add openai=2.13.0`；卸载 `uv remove openai`。
- `pip`：Python 官方的包管理工具，提供查找、下载、安装、卸载功能。
- `uv`：替代 pip 的工具，效率更高、功能更强，兼容 pip。
- **API Key 不要写死在代码里**（极易泄露），应保存在本地**环境变量** `DEEPSEEK_API_KEY` 中，代码里用 `os.environ.get()` 读取。
- 新配置的环境变量需要**关闭 PyCharm 再重新打开**才生效。
- 创建客户端：`OpenAI(api_key=..., base_url="https://api.deepseek.com")`。
- 取结果：`response.choices[0].message.content`。

**示例**：
```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": "你是一名温柔可爱的AI助理, 请以温柔可爱的语气回答用户的问题"},
        {"role": "user", "content": "你是谁?"},
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

print(response.choices[0].message.content)
```

**输出/结论**：`base_url` 指向 DeepSeek，`extra_body` 用于传 OpenAI SDK 没有原生支持的 DeepSeek 专属参数（如 `thinking`）。

### 考点13：FastAPI 入门（实例化 / @app.get / uvicorn.run）

**定义**：FastAPI 是一个现代、快速、高性能的 Web 框架，基于标准 Python 类型提示构建 API 接口服务（官网 https://fastapi.org.cn）。

**要点**：
- 安装：`uv add fastapi uvicorn`。
- `uvicorn`：专门为现代 Python Web 框架（FastAPI、Starlette）设计的高性能服务器，负责"跑起来"。
- 四步流程：
  1. 安装 `fastapi`、`uvicorn`；
  2. `app = FastAPI()` 创建实例；
  3. 用 `@app.get("/路径")` 装饰器把函数绑定到路径上；
  4. 用 `uvicorn.run(app, host=..., port=8000)` 部署运行。
- `@` 是装饰器：在不修改原函数代码的前提下，给函数动态添加额外功能；这里的装饰器就是**绑定函数与访问路径**（`app` 是实例名，`get` 是请求方式）。
- 启动方式二选一：
  - 命令行：`uvicorn 模块名:实例名 --reload`，如 `uvicorn FastAPI-Demo:app --reload`；
  - 代码内：`uvicorn.run(app, host="0.0.0.0", port=8000)`，然后直接右键运行（**推荐**）。
- `host="0.0.0.0"` 表示监听本机所有网卡（局域网可访问），`127.0.0.1` 只允许本机访问。
- 函数返回值会被自动序列化为 JSON 响应体。

**示例**：
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def hello():
    print("你好,欢迎进入后端系统")
    return "你好,这是我给你响应的数据"

@app.get("/list")
def user_list():
    return [
        {"id": 1001, "name": "Alice", "hobby": "coding"},
        {"id": 1002, "name": "Bob", "hobby": "sports"}
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

**输出/结论**：访问 `http://localhost:8000/` 返回欢迎字符串；访问 `http://localhost:8000/list` 返回用户列表 JSON。

### 考点14：路径参数与查询参数

> 讲义只给出了固定路径示例，路径参数与查询参数按 FastAPI 标准用法补全。

**定义**：
- **路径参数**：写在 URL 路径里的变量，如 `/users/{user_id}`，函数参数名与 `{}` 内名字一致即可自动接收。
- **查询参数**：不在路径模板中声明的函数参数，FastAPI 自动视为查询参数，对应 URL 中 `?key=value` 部分。

**要点**：
- 路径参数用类型注解即可自动转换类型（`user_id: int`），传非数字会返回 422 参数校验错误。
- 查询参数通过**默认值**区分必填/可选：`page: int = 1` 有默认值即可选，`q: str` 无默认值即必填。
- 两种参数可混用：路径参数在路径里，其余在 `?` 之后，用 `&` 分隔多个。
- 顺序不影响：FastAPI 按函数签名与路径模板匹配，而不是按参数位置。

**示例**：
```python
from fastapi import FastAPI

app = FastAPI()

# 路径参数
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id, "type": type(user_id).__name__}

# 查询参数（page/size/keyword 都不在路径里）
@app.get("/users")
def list_users(page: int = 1, size: int = 10, keyword: str | None = None):
    return {"page": page, "size": size, "keyword": keyword}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

**输出/结论**：`GET /users/7` 返回 `{"user_id":7,"type":"int"}`（字符串被自动转成 int）；`GET /users?page=2&size=5` 返回 `{"page":2,"size":5,"keyword":null}`。

### 考点15：Pydantic 模型（BaseModel）

**定义**：Pydantic 是一个 Python 数据验证库，把数据结构定义为带属性的类，每个属性指定类型；创建实例时自动完成**数据验证、转换、序列化和反序列化**，广泛用于 FastAPI 保证数据类型安全与完整性。

**要点**：
- 定义方式：类继承 `BaseModel`，用**类型注解**逐个声明属性（`id: int`、`name: str`）。
- **创建对象时必须用关键字参数**：`User(id=1, name="Alice")`；继承 `BaseModel` 后，`__init__` 要求属性以关键字形式传递，代码更易读、易维护。
- FastAPI 会自动按模型校验、转换数据，类型不符会返回 422。
- 可选属性给默认值：`age: int | None = None`，这样构建对象时可以不传 `age`。
- 模型对象作为返回值时，FastAPI 自动序列化为 JSON。

**示例**：
```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class User(BaseModel):
    id: int
    name: str
    age: int | None = None          # 有默认值 → 可选

@app.get("/users")
def get_users():
    return [
        User(id=1, name="Alice", age=18),
        User(id=2, name="Bob", age=20),
        User(id=3, name="Charlie")  # 不传 age 也合法
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**输出/结论**：返回 JSON 中 Charlie 的 `age` 为 `null`；若把 `id="abc"` 传进来，Pydantic 会校验失败。

### 考点16：Swagger 接口文档（/docs）

**定义**：Swagger 是 FastAPI 自动生成的在线接口文档，支持直接在页面上调试请求。

**要点**：
- 作用：展示接口信息、调试接口功能。
- 访问路径：`http://localhost:8000/docs`。
- 项目级信息：创建实例时指定 `FastAPI(title=..., description=..., version=...)`。
- 接口级信息：在装饰器上指定 `summary`（接口标题）、`description`（功能描述）、`response_model`（返回值类型）、`tags`（分组标签）。
- `response_model=list[User]` 让文档显示返回的是"用户列表"，同时约束实际返回结构。

**示例**：
```python
from fastapi import FastAPI
from pydantic import BaseModel

class User(BaseModel):
    id: int
    name: str
    hobby: str

app = FastAPI(
    title="FastAPI 入门",
    description="这是一个FastAPI入门示例",
    version="0.1.0"
)

@app.get("/", summary="欢迎功能", description="返回一个欢迎字符串",
         response_model=str, tags=["欢迎"])
def hello():
    return "你好,这是我给你响应的数据"

@app.get("/list", summary="用户列表", description="返回用户列表",
         response_model=list[User], tags=["用户查询"])
def user_list():
    return [
        User(id=1001, name="Alice", hobby="coding"),
        User(id=1002, name="Bob", hobby="sports")
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**输出/结论**：打开 `/docs` 能看到项目标题、描述、版本，以及按 `tags` 分组、带 `summary` 说明的两个接口，并可点"Try it out"直接发请求。

### 考点17：同步与异步

**定义**：
- 同步（Synchronous）：做完一件事再开始下一件，前一件没完成就得等着。特点：**阻塞、等待、串行**。
- 异步（Asynchronous）：发起一件事后直接继续做其他事，无需原地等待。特点：**非阻塞、不等待、并发**。

**要点**：
- 同步性能较低，不能充分利用资源；异步性能较高，可以充分利用资源。
- 典型场景：网络请求、数据库查询、文件读写这类 **I/O 等待**，用异步收益最大。
- 注意术语细节：讲义在"特点"里写"并行"，在解释里写"并发"——严格说异步是**并发**（同一时间段内交替推进），不是多核同时执行的并行。

**输出/结论**：同步是"排队等",异步是"先挂号,好了叫你"。

### 考点18：进程、线程、协程

**定义**：操作系统实现"同时做多件事"的三个层级单位。

**要点**：
- **进程**：每个运行的程序（微信、Chrome、百度网盘）就是一个进程，操作系统给每个进程分配独立的内存等资源。
- **线程**：进程内部可以包含多个线程，是**真正干活的最小单位**。如 Chrome 一个线程渲染网页、一个线程下载文件、一个线程播放视频，可同时进行。
- **协程**：线程里更小的单位，是可以在执行过程中暂停并让出控制权、稍后从暂停处继续执行的**轻量级**程序组件；属于**用户态**的轻量级异步任务，多个协程可在同一线程内协作式调度，遇到 I/O 等待时主动让出控制权。
- 层级关系：进程 ⊃ 线程 ⊃ 协程；协程切换在用户态完成，开销远小于线程切换。

**输出/结论**：一句话——"进程是资源分配单位，线程是 CPU 调度单位，协程是用户态的轻量任务"。

### 考点19：async / await 与事件循环

**定义**：FastAPI 原生支持异步编程，用 `async def` 定义路径操作函数，配合 `await` 调用异步操作，即可实现高性能的异步请求处理。

**要点**：
- `async` 修饰的函数叫**协程函数**，调用它返回的是**协程对象**，不会立刻执行。
- `await` 的作用：**暂停当前协程（挂起），把控制权交还给事件循环**，等被等待的对象就绪后再从暂停处继续。
- `await` 后面必须是**可等待对象**（协程 / 任务）；`await` 所在的函数**必须**被 `async` 修饰。
- **事件循环**：异步程序的调度中心，负责在多个协程之间切换，谁在等 I/O 就先让别人跑。
- `asyncio.gather(*协程)`：一次性调度多个协程并发执行，等全部完成后才继续往下走。
- 两条铁律（背下来）：
  1. 调用的函数是 `async` 修饰的耗时函数，调用时必须加 `await`；
  2. 函数里用了 `await`，这个函数必须定义为 `async`。
- 同步里用 `time.sleep(3)`，异步里必须换成 `await asyncio.sleep(3)`，否则会阻塞整个事件循环。

**示例**：
```python
import asyncio
import time
from fastapi import FastAPI

app = FastAPI(title="异步编程演示")

# 同步任务
def mock_io_task():
    print("开始查询数据...")
    time.sleep(3)                 # 固定等待 3 秒
    print("数据查询完成...")

@app.get("/sync_demo")
def sync_handle():
    t1 = time.time()
    mock_io_task()
    mock_io_task()
    mock_io_task()                # 依次等待，约 9 秒
    cost = round(time.time() - t1, 2)
    return {"模式": "同步串行", "执行耗时(秒)": cost}

# 异步任务
async def mock_async_task():
    print("开始查询数据...")
    await asyncio.sleep(3)
    print("数据查询完成...")

@app.get("/async_demo")
async def async_handle():
    t1 = time.time()
    await asyncio.gather(         # 3 个任务并发，总耗时约 3 秒
        mock_async_task(),
        mock_async_task(),
        mock_async_task()
    )
    cost = round(time.time() - t1, 2)
    return {"模式": "异步并发", "执行耗时(秒)": cost}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

**输出/结论**：`/sync_demo` 耗时约 9 秒（3+3+3），`/async_demo` 耗时约 3 秒；任务逻辑完全相同，差别只在于"等"的方式。

## 三、代码模板库

### 模板1：DeepSeek 单轮调用（SDK 版）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

response = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[
        {"role": "system", "content": "你是一名温柔可爱的AI助理"},
        {"role": "user", "content": "你是谁?"},
    ],
    stream=False,
    reasoning_effort="high",
    extra_body={"thinking": {"type": "enabled"}}
)

print(response.choices[0].message.content)
```

### 模板2：DeepSeek 多轮会话（上下文拼接）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com"
)

history = [
    {"role": "system", "content": "你是一名可爱的AI助手, 你的名字叫小甜甜"}
]

def chat(question):
    history.append({"role": "user", "content": question})
    resp = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=history,          # 每次带上全部历史
        stream=False
    )
    answer = resp.choices[0].message.content
    history.append({"role": "assistant", "content": answer})   # 关键：把回复也存进历史
    return answer

print(chat("12个苹果,3个人怎么均分?"))
print(chat("那2个人呢?"))
```

### 模板3：FastAPI 最小可运行服务

```python
from fastapi import FastAPI

app = FastAPI(title="Demo", description="最小示例", version="1.0.0")

@app.get("/")
def root():
    return {"message": "Hello, World!"}

@app.get("/list")
def user_list():
    return [
        {"id": 1001, "name": "Alice", "hobby": "coding"},
        {"id": 1002, "name": "Bob", "hobby": "sports"}
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

### 模板4：路径参数 + 查询参数

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/courses/{course_id}")
def get_course(course_id: int, verbose: bool = False):
    return {"course_id": course_id, "verbose": verbose}

@app.get("/courses")
def list_courses(page: int = 1, size: int = 10, keyword: str | None = None):
    return {"page": page, "size": size, "keyword": keyword}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

### 模板5：Pydantic 模型 + Swagger 文档

```python
from fastapi import FastAPI
from pydantic import BaseModel

class User(BaseModel):
    id: int
    name: str
    age: int | None = None

app = FastAPI(title="FastAPI 入门", description="演示项目", version="0.1.0")

@app.get("/users", summary="用户列表", description="返回全部用户",
         response_model=list[User], tags=["用户查询"])
def get_users():
    return [User(id=1, name="Alice", age=18), User(id=2, name="Bob")]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

### 模板6：同步 vs 异步耗时对比

```python
import asyncio
import time
from fastapi import FastAPI

app = FastAPI(title="异步编程演示")

def sync_task():
    time.sleep(1)

async def async_task():
    await asyncio.sleep(1)

@app.get("/sync")
def sync_demo():
    t1 = time.time()
    for _ in range(3):
        sync_task()                     # 串行：约 3 秒
    return {"模式": "同步串行", "耗时": round(time.time() - t1, 2)}

@app.get("/async")
async def async_demo():
    t1 = time.time()
    await asyncio.gather(*(async_task() for _ in range(3)))   # 并发：约 1 秒
    return {"模式": "异步并发", "耗时": round(time.time() - t1, 2)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## 四、典型题与标准答案

### 题1（简答）
**问**：IP、域名、端口分别解决什么问题？各举一个特殊值。
**答**：IP 用于唯一定位互联网上的一台设备，特殊值是 `127.0.0.1`（本地回环地址，代表本机）。域名用于降低 IP 的书写与记忆成本，特殊值是 `localhost`（本机域名，等价于 `127.0.0.1`）。端口用于标识设备上正在运行的程序，取值范围 0~65535，HTTP 默认端口 80、HTTPS 默认端口 443。三者组合起来才能精确访问一个服务，如 `http://localhost:8000/users`。

### 题2（简答）
**问**：在浏览器输入 `www.baidu.com` 回车后，到看到页面，中间发生了什么（从域名角度）？
**答**：首先访问 DNS（域名解析服务器），DNS 中记录了域名与 IP 的对应关系，据此把 `www.baidu.com` 解析成对应的 IP 地址（例如 `110.242.69.21`）；然后根据该 IP 地址找到对应的服务器，访问其中运行的服务；服务端处理请求后返回响应，浏览器解析响应渲染页面。核心是"域名给人记，DNS 负责翻译，IP 负责定位"。

### 题3（简答）
**问**：HTTP 是什么？请求报文和响应报文各由哪几部分组成？
**答**：HTTP 是超文本传输协议，规定了客户端和服务器之间数据传输的规则，只有双方都遵循统一规则，请求才能被读懂、响应才能被解析。请求报文由请求行（请求方式、资源路径、协议版本）、请求头（`key: value`）、请求体三部分组成；响应报文由响应行（协议版本、状态码、状态码描述）、响应头、响应体三部分组成。两者的头和体之间都有一个空行作为分隔标记。

### 题4（简答）
**问**：GET 和 POST 有什么区别？
**答**：GET 的请求参数拼接在请求行的 URL 中，形式为 `?key=value&key=value`，没有请求体，参数大小在浏览器中有限制；POST 的请求参数放在请求体中，大小没有限制。此外 GET 通常用于查询数据、可被浏览器缓存和收藏，POST 通常用于提交数据。判断方法很简单：看参数在"请求行"还是在"请求体"。

### 题5（简答）
**问**：状态码 200、400、404、500 分别代表什么？
**答**：200 表示客户端请求成功；400 表示请求参数错误（客户端传的数据有问题）；404 表示请求的资源不存在，通常是 URL 输入有误或网站资源已被删除；500 表示服务器发生了不可预期的错误（服务端代码异常）。记忆技巧：2xx 成功、4xx 客户端问题、5xx 服务端问题。

### 题6（简答）
**问**：调用 DeepSeek 的接口信息包括哪些？其中哪些是必填参数？
**答**：URL 为 `https://api.deepseek.com/chat/completions`，请求方式为 POST；请求头需要 `Content-Type: application/json` 和 `Authorization: Bearer ${DEEPSEEK_API_KEY}`；请求体是 JSON，包含 `model`、`messages`、`thinking`、`reasoning_effort`、`stream` 等。其中**只有 `model` 和 `messages` 是必填**，其余均为可选。

### 题7（简答）
**问**：`messages` 中的 `role` 有哪几种？分别是什么含义？
**答**：三种。`system` 是系统提示词，用于给大模型设定人设、角色和整体规则；`user` 是用户提示词，即用户发送给大模型的消息；`assistant` 是大模型返回的消息。三者按对话顺序交替排列，构成完整上下文。

### 题8（简答）
**问**：大模型为什么需要"会话记忆"？它是怎么实现的？有什么缺点和优化方案？
**答**：DeepSeek 这类大模型本身没有记忆能力，服务端不会保存用户请求的上下文，每次请求都是独立的。所以要实现会话记忆，必须在每次请求时把之前所有对话历史按顺序拼接进 `messages` 一起发送，行业上称为上下文拼接（Full Context）。优点是无需额外组件、全平台兼容、效果稳定；缺点是上下文无限膨胀、消耗大量 Token、受模型最大 Token 限制、长对话冗余。优化方案有三：滑动窗口/截断历史（只留最近 N 轮）、压缩上下文（把早期对话总结成短文本）、RAG 检索增强（只喂相关历史）。

### 题9（简答 + 代码）
**问**：用 Python 调用 DeepSeek 的步骤是什么？为什么 API Key 不写死在代码里？
**答**：① 安装 `openai` 库（`uv add openai`）；② 从环境变量读取 `DEEPSEEK_API_KEY`；③ 用 `OpenAI(api_key=..., base_url="https://api.deepseek.com")` 创建客户端；④ 调用 `client.chat.completions.create(...)` 传 `model` 和 `messages`；⑤ 从 `response.choices[0].message.content` 取回复。API Key 是账号秘钥，属于敏感数据，写死在代码中一旦代码泄露（如提交到 Git）就会被人盗用，所以应保存在本地环境变量中，代码只读取变量。
```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ.get('DEEPSEEK_API_KEY'),
                base_url="https://api.deepseek.com")
resp = client.chat.completions.create(
    model="deepseek-v4-pro",
    messages=[{"role": "user", "content": "你是谁?"}]
)
print(resp.choices[0].message.content)
```

### 题10（简答 + 代码）
**问**：FastAPI 开发一个接口的四步流程是什么？`@app.get("/users")` 这个装饰器起什么作用？
**答**：① 安装 `fastapi` 与 `uvicorn`；② `app = FastAPI()` 创建实例；③ 定义路径操作函数并加 `@app.get("/路径")` 装饰器绑定路径；④ 用 `uvicorn.run(app, host=..., port=8000)` 启动（或命令行 `uvicorn 模块名:app --reload`）。`@` 是装饰器语法，能在不修改原函数代码的前提下给函数动态添加功能；这里的装饰器用于把函数与访问路径绑定起来，`app` 是 FastAPI 实例名，`get` 是请求方式，访问该路径时执行被装饰的函数，函数返回值自动转为 JSON 响应。
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/users")
def get_users():
    return [{"id": 1, "name": "Alice"}]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

### 题11（简答）
**问**：FastAPI 中路径参数和查询参数怎么区分？各举一例。
**答**：写在路径模板 `{...}` 里的叫路径参数，函数中同名参数会自动接收，且会按类型注解自动转换类型；没有出现在路径模板中的函数参数自动视为查询参数，对应 URL 中 `?key=value` 部分，用默认值区分必填与可选（有默认值即可选）。例如 `@app.get("/users/{user_id}")` + `def get_user(user_id: int)` 是路径参数，访问 `/users/7`；`@app.get("/users")` + `def list_users(page: int = 1)` 是查询参数，访问 `/users?page=2`。

### 题12（简答）
**问**：Pydantic 是什么？在 FastAPI 中怎么用？有什么注意事项？
**答**：Pydantic 是 Python 的数据验证库，把数据结构定义为带属性的类，每个属性用类型注解指定类型，创建实例时自动完成验证、转换、序列化和反序列化。用法是类继承 `BaseModel`，再声明带类型的属性，FastAPI 会自动按模型校验入参与返回值。注意事项有三：创建对象**必须使用关键字参数**；类型不符会校验失败（FastAPI 返回 422）；可选属性要给默认值，如 `age: int | None = None`。

### 题13（简答）
**问**：Swagger 文档是什么？如何访问？如何让文档更完整？
**答**：Swagger 是 FastAPI 根据代码自动生成的在线接口文档，既能展示接口信息，也支持在页面上直接调试请求。访问路径是 `http://localhost:8000/docs`。要让文档更完整：创建实例时指定 `FastAPI(title=..., description=..., version=...)` 描述整个项目；在接口装饰器上指定 `summary`（接口标题）、`description`（功能描述）、`response_model`（返回值类型）、`tags`（分组标签）。

### 题14（简答）
**问**：同步与异步的区别是什么？请从"特点"和"资源利用"两方面说明。
**答**：同步是指做完一件事再开始下一件，前面没完成就得等着，特点是阻塞、等待、串行，性能较低，不能充分利用资源。异步是发起一件事后直接继续做其他事，无需原地等待，特点是非阻塞、不等待、并发，性能较高，可以充分利用资源。异步特别适合 I/O 密集场景，如网络请求、数据库查询、文件读写。

### 题15（简答）
**问**：进程、线程、协程有什么区别和联系？
**答**：进程是每个运行的程序，操作系统为其分配独立的内存等资源；线程是进程内部真正干活的最小单位，一个进程可包含多个线程，可同时执行不同任务；协程是线程里更小的单位，是可以在执行中暂停并让出控制权、稍后从暂停处继续执行的用户态轻量级异步任务，多个协程可在同一线程内协作式调度，遇到 I/O 等待主动让出控制权。三者是包含关系：进程 ⊃ 线程 ⊃ 协程，协程切换在用户态完成、开销最小。

### 题16（简答 + 代码）
**问**：`async` 和 `await` 分别是什么？使用时有哪些硬性要求？
**答**：`async` 修饰的函数叫协程函数，调用它返回的是协程对象而非执行结果；`await` 用于暂停当前协程（挂起），把控制权交还给事件循环，等被等待对象就绪后再从暂停处继续。硬性要求有三：`await` 后面必须是可等待对象（协程/任务）；`await` 所在的函数必须被 `async` 修饰；异步函数里不能用 `time.sleep`，要用 `await asyncio.sleep`，否则会阻塞整个事件循环。要让多个任务并发，用 `await asyncio.gather(任务1, 任务2, ...)`。
```python
import asyncio

async def task(name):
    await asyncio.sleep(1)
    return name

async def main():
    results = await asyncio.gather(task("A"), task("B"), task("C"))
    print(results)      # 约 1 秒完成，['A', 'B', 'C']

asyncio.run(main())
```

### 题17（编程）
**问**：写一个 FastAPI 接口 `GET /users/{user_id}`，返回该用户信息；用户不存在时返回 404。
**答**：
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

class User(BaseModel):
    id: int
    name: str
    age: int | None = None

app = FastAPI(title="用户服务", version="1.0.0")

USERS = {
    1: User(id=1, name="Alice", age=18),
    2: User(id=2, name="Bob", age=20),
}

@app.get("/users/{user_id}", summary="查询单个用户",
         response_model=User, tags=["用户查询"])
def get_user(user_id: int):
    if user_id not in USERS:
        raise HTTPException(status_code=404, detail="用户不存在")
    return USERS[user_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```
访问 `/users/1` 返回用户 JSON；访问 `/users/99` 返回 404 与 `{"detail":"用户不存在"}`。

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 把 IP 当成"程序地址" | IP 定位**设备**，端口才定位**设备上的程序** |
| 认为 `localhost` 是另一个服务器的地址 | `localhost` 就是本机，作用与 `127.0.0.1` 完全一致 |
| 说不清 80 和 443 | HTTP 默认 80，HTTPS 默认 443；不写端口时走默认端口 |
| 认为域名本身负责路由 | 域名只负责"好记"，DNS 解析成 IP 后由 IP 定位 |
| 混淆 URI 与完整 URL | 请求行里的 `/api/courses` 是 URI（不含协议、IP、端口） |
| 说 GET 也能带请求体传参 | GET 参数在请求行 URL 中，没有请求体，且长度有限制 |
| 忘了请求头/响应头与 body 之间的空行 | 空行是"头结束"的标记，报文格式必须保留 |
| 400 与 500 归因混乱 | 400 是客户端参数错，500 是服务端代码错，404 是资源不存在 |
| `Authorization` 写成裸 Key | 必须是 `Bearer ${DEEPSEEK_API_KEY}`，`Bearer ` 前缀不能省 |
| 忘记 `Content-Type: application/json` | 调大模型必须声明请求体是 JSON，否则服务端解析失败 |
| 以为 `messages` 里的 `assistant` 可以不存 | 会话记忆必须把模型回复也追加进历史，否则下一轮接不上 |
| 以为大模型服务端会记住上下文 | 服务端不保存上下文，每轮都要把完整历史拼进 `messages` |
| 把 API Key 硬编码在代码里 | 用环境变量 `DEEPSEEK_API_KEY` + `os.environ.get()` 读取 |
| 配好环境变量后在旧 PyCharm 里调试 | 需关闭 PyCharm 重新打开，环境变量才会生效 |
| 装了 fastapi 没装 uvicorn | 两个都要装：`uv add fastapi uvicorn`，uvicorn 负责运行服务 |
| 命令行写 `uvicorn app:app` 但文件名不叫 app | 格式是 `uvicorn 模块名:实例名 --reload`，模块名要对应真实文件名 |
| 用 `@app.get` 装饰了却没启动服务 | 必须 `uvicorn.run(...)` 或命令行启动，否则无法访问 |
| Pydantic 模型用位置参数创建 | 必须关键字传参：`User(id=1, name="Alice")` |
| 可选字段不给默认值 | 写成 `age: int | None = None`，否则该字段必填 |
| 把路径参数当查询参数写 | `{user_id}` 写在路径模板里才是路径参数，其余参数自动是查询参数 |
| 异步函数里用 `time.sleep()` | 必须换成 `await asyncio.sleep()`，否则阻塞事件循环 |
| 在普通 `def` 函数里写 `await` | 含 `await` 的函数必须用 `async def` 定义 |
| 以为 `async` 函数一调用就执行 | 调用只返回协程对象，必须 `await` 或交给事件循环才执行 |
| 认为异步等于多核并行 | 异步是并发（交替推进），不是多核同时执行的并行 |

## 六、一句话记忆卡

- Web 三件套：前端管界面，服务端管逻辑，数据库管存储。
- IP：设备在互联网的唯一身份证，`127.0.0.1` 就是本机。
- 域名：给人记的名字，DNS 负责翻译成 IP，`localhost` 是本机域名。
- 端口：0~65535 标识运行中的程序，HTTP 走 80，HTTPS 走 443。
- HTTP：客户端与服务器约定好的说话规则，请求有行/头/体，响应也有行/头/体。
- GET 与 POST：GET 参数在 URL 里、有长度限制；POST 参数在请求体里、无长度限制。
- 状态码：200 成功、400 参数错、404 找不到、500 服务器崩。
- DeepSeek 三要素：POST 到 `/chat/completions`，头带 `Bearer` Key，体带 `model` + `messages`。
- 三种 role：system 定人设，user 提问题，assistant 是模型的回答。
- 会话记忆：模型不会记，把历史全塞进 `messages` 就是记忆。
- FastAPI 四步：装包 → `FastAPI()` → `@app.get` → `uvicorn.run`。
- 路径参数与查询参数：写在 `{}` 里的是路径参数，剩下的自动是 `?key=value` 查询参数。
- Pydantic：继承 `BaseModel`，类型注解即校验，关键字传参，默认值即选填。
- Swagger：打开 `/docs` 就能看文档、点按钮直接调接口。
- 同步异步：同步排队等（阻塞串行），异步先挂号（非阻塞并发）。
- 进程/线程/协程：进程分资源、线程干活、协程最轻量且在用户态切换。
- async/await：`async` 造协程，`await` 让出控制权给事件循环；含 `await` 必 `async`。
