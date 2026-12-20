# day13 项目重构与 FastAPI 进阶（Depends / APIRouter / lifespan）

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/TFMiwKrnQihRrAklbNWcHUKtnkf
> 一句话主旨：用 Depends + yield 把「获取/释放 Session」从每个接口中抽走，再用「拆分包 + APIRouter」把单文件项目分层，最后用 lifespan 把数据库连接池的创建与销毁精确挪到项目启动与关闭时刻。

## 一、知识地图

- 1.1 问题：每个接口都在重复「取 session → 业务 → 关 session」
- 1.2 解决方案：依赖注入 `Depends`
- 1.3 `yield` 生成器：把资源获取与释放写进同一个函数
- 1.4 异常时 `rollback`、无论如何 `finally close` 的三段式写法
- 2.1 重构动因：可读性差、职责混乱、协作冲突
- 2.2 拆分模块 vs 拆分包（平铺多文件 vs 包结构）
- 2.3 `app/db`：`database.py`（引擎/工厂/依赖）+ `models.py`（模型）+ `__init__.py`（对外暴露）
- 2.4 `app/schemas`：Pydantic 模型集中管理
- 2.5 `app/ai`：OpenAI 客户端与系统提示词
- 2.6 `app/routers`：按业务把接口拆成 presets / sessions / chat
- 3.1 路由的本质：URL + 请求方法 → 处理函数的映射
- 3.2 `APIRouter`：迷你版 FastAPI，`prefix` + `tags`
- 3.3 `include_router`：把子路由拼回主应用
- 4.1 生命周期 `lifespan`：启动前与关闭后两个钩子
- 4.2 `@asynccontextmanager` + `yield` 实现生命周期
- 4.3 `init_db` / `close_db` / `engine.dispose()` 控制连接池生死

## 二、核心考点详解

### 考点1：为什么需要 Depends（依赖注入）

**定义**：`Depends` 是 FastAPI 的依赖注入（Dependency Injection）机制，用于在路由处理函数执行前自动获取所需资源或执行初始化逻辑，实现「声明式依赖」。简单说：你只声明「我需要什么」，FastAPI 负责「怎么拿」。

**要点**：
- 重构前的代码，每个接口都是固定三步：获取 session → 执行业务操作 → 关闭 session。这段代码在每个接口里重复，且容易漏写 `close()`。
- `Depends` 把「获取资源」与「使用资源」分离：路由函数只写业务逻辑，资源的准备与释放交给框架。
- 可被注入的资源不限于数据库连接，还包括鉴权信息、日志、配置等。
- 使用分两步：
  1. 定义一个负责管理资源的函数（如 `get_session()`，放在 `db` 包中）；
  2. 在路由函数参数上写 `session: AsyncSession = Depends(get_session)`。
- 好处：消除重复、不会漏关资源、便于统一改造（改一处即全局生效）、方便测试时替换依赖。

**示例**：
```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

@app.get("/api/presets", summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session)):
    # 函数体内不再出现 session_factory() 与 session.close()
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    return {"code": 200, "data": result.scalars().all()}
```

**输出/结论**：路由函数的签名从「自己去拿资源」变成「声明需要资源」，这是依赖注入最本质的变化。

### 考点2：用 yield 生成器管理资源的获取与释放

**定义**：生成器（Generator）是一种特殊的迭代器，函数中出现 `yield` 即为生成器。它不会一次性生成所有数据，而是记住当前执行位置，每次被请求时才继续往下执行。

**要点**：
- `yield` 是函数的「暂停键」：
  - `yield session` 先把 session 交出去（返回给调用者），函数在此**挂起**，局部变量与执行位置全部保留；
  - 等依赖的使用方（路由函数）执行完毕后，再回到 `yield` 处继续往下走，执行后面的清理代码。
- 与 `return` 的对比：

| 关键字 | 行为 | 函数状态 |
|---|---|---|
| `return` | 返回值，函数结束，所有局部变量销毁 | 死亡 |
| `yield` | 返回值，函数暂停，保留局部变量与执行位置 | 挂起 |

- 因此「获取资源」写在 `yield` 之前，「释放资源」写在 `yield` 之后，天然形成「前半段准备、后半段收尾」的结构。
- 释放逻辑必须放在 `finally` 中，才能保证无论业务是否抛异常都会执行。

**示例**：
```python
async def get_session():
    session = session_factory()
    try:
        yield session            # 交给路由函数使用，函数在此暂停
    except Exception:
        await session.rollback() # 业务出错：回滚事务
        raise                    # 重新抛出，交给全局异常处理器
    finally:
        await session.close()    # 无论如何：关闭会话，归还连接
```

**输出/结论**：`yield` 前是「资源准备」，`yield` 后是「资源回收」；`finally` 保证回收一定执行，`raise` 保证异常不被吞掉。

### 考点3：Depends 的完整执行流程

**定义**：FastAPI 在调用路由函数之前，先解析函数签名中的 `Depends`，把依赖函数的产出注入到对应参数，再执行路由函数，最后执行依赖中 `yield` 之后的收尾代码。

**要点**：
1. 请求到达 `/api/presets`；
2. FastAPI 发现参数声明了 `session: AsyncSession = Depends(get_session)`，先调用 `get_session()`；
3. `get_session()` 执行到 `yield session`，产出一个 `AsyncSession` 对象并挂起；
4. FastAPI 把这个对象注入到路由函数的 `session` 参数；
5. 路由函数此时才真正开始执行；
6. 路由函数返回后，回到 `get_session()` 的 `yield` 处继续，执行 `finally` 中的 `await session.close()`。

**示例**：
```python
# 依赖端
async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()

# 使用端
@router.get("/presets")
async def load_presets(session: AsyncSession = Depends(get_session)):
    ...
```

**输出/结论**：请求级资源（Session）的生命周期由框架托管，范围严格限定在「一次请求」内，既不会提前关闭，也不会泄漏。

### 考点4：三段式依赖模板（try / except rollback / finally close）

**定义**：依赖函数中必须写全「正常产出、异常回滚、必定关闭」三种路径，这是事务安全与资源安全的统一模板。

**要点**：
- `try` 段：`yield session`，把资源交出去。
- `except Exception`：捕获业务执行期间的任何异常，先 `await session.rollback()` 撤销本次事务中未提交的变更，然后 `raise` 把异常继续抛给全局异常处理器（`@app.exception_handler(Exception)`）。
- `finally`：`await session.close()`，无论成功、失败、异常都执行。
- `raise` 不能省：省略会吞掉异常，导致接口返回 200 但实际失败，前端拿不到错误信息。
- 回滚的意义：一个请求内可能已执行多条语句（如删消息、删会话），中途失败必须整体撤销，避免数据不一致。

**示例**：
```python
async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```

**输出/结论**：`yield` 负责「给」，`except + rollback + raise` 负责「错」，`finally + close` 负责「收」；三者缺一，都会留下事务或连接层面的隐患。

### 考点5：为什么要重构（三个问题）

**定义**：重构是在不改变外部功能的前提下，按职责重新组织代码结构，使项目可读、可维护、可协作。

**要点**：
- 重构前的 `main.py` 一个文件里塞了：FastAPI 实例创建、日志配置、Pydantic 模型、系统提示词、AI 客户端、工具函数、全部 API 接口、异常处理器、启动代码。
- 由此产生三个问题：
  1. **可读性差**：单文件几百行，定位某个接口要长距离滚动。
  2. **职责混乱**：配置、模型、路由、工具函数混在一起，没有边界。
  3. **协作冲突**：多人同时改同一个文件，Git 冲突频繁，合并成本高。
- 解决思路：在设计阶段就按「职责」把项目拆成多个模块/包，每个模块只做一件事。
- 拆分不只为了「文件变小」，更是为了「改动收敛」：改数据库配置只动 `db/database.py`，改接口只动对应 router。

**示例**：
```text
重构前：main.py（1000+ 行，什么都干）
重构后：app/db、app/schemas、app/ai、app/routers + main.py（只做装配与启动）
```

**输出/结论**：重构的判断标准不是行数，而是「一个改动是否需要跨多个不相关的位置」。

### 考点6：拆分模块 vs 拆分包

**定义**：「拆分模块」是把一个大 py 文件按职责拆成若干个平铺的 py 文件；「拆分包」是再用文件夹（包）把这些模块归类管理。

**要点**：
- 方式一（拆分模块），平铺结构：
```text
ai_partner/
  ├── config.py      # 与 AI 交互的配置信息
  ├── database.py    # SQLAlchemy 连接数据库信息
  ├── models.py      # ORM 模型
  ├── router.py      # API 接口
  └── main.py        # 程序入口
```
  问题：**模块膨胀**。以 `models.py` 为例，3 个模型尚可，一旦增长到几十个模型，单文件就难以维护（原文判断：超过 5~6 个模型就开始难维护）。
- 方式二（拆分包），包结构：
```text
ai_partner/
  ├── app/
  │    ├── ai/            # AI 交互基础信息
  │    │    ├── __init__.py
  │    │    └── config.py
  │    ├── db/            # 数据库相关
  │    │    ├── __init__.py
  │    │    ├── database.py
  │    │    └── models.py
  │    ├── routers/       # 各业务模块的路由
  │    │    ├── __init__.py
  │    │    ├── presets.py
  │    │    ├── sessions.py
  │    │    └── chat.py
  │    └── schemas/       # Pydantic 模型
  │         ├── __init__.py
  │         └── schemas.py
  └── main.py             # 程序入口
```
- `__init__.py` 的作用：标记该目录是一个包、描述包的信息、定义对外暴露的功能（简化外部导入）、控制 `import *` 的行为（配合 `__all__`）。
- 两种方式并不互斥，企业中都使用：平铺模块适合「一次性脚本」，包结构适合「持续演进的项目」；实际往往是先按方式一拆，不够用了再升级为方式二。

**示例**：
```python
# app/db/__init__.py —— 定义对外暴露的功能
from .database import get_session
from .models import Base, AiPreset, AiSession, AiMessage

# 控制 import * 的导入行为
__all__ = ["Base", "get_session", "AiPreset", "AiSession", "AiMessage"]
```

**输出/结论**：`from .database import ...` 中的 `.` 表示「当前目录」，即从同包的 `database.py` 导入；有了 `__init__.py` 的再导出，外部只需 `from app.db import get_session, AiPreset`。

### 考点7：db 包的分层（database.py / models.py / __init__.py）

**定义**：`app/db` 包负责全部数据库相关代码，并按「配置」与「模型」再分层：`database.py` 只放引擎、会话工厂、会话依赖；`models.py` 只放 ORM 模型；`__init__.py` 只做对外导出。

**要点**：
- `database.py`：`create_async_engine` 创建引擎 → `async_sessionmaker` 创建会话工厂 → `get_session()` 依赖函数。
- `models.py`：`class Base(DeclarativeBase)` 声明基类，然后定义 `AiPreset`、`AiSession`、`AiMessage` 三个模型。
- `__init__.py`：把两边的公共成员再导出，外部统一从 `app.db` 导入。
- 分层依据是「变化原因」：换数据库/调整连接参数只改 `database.py`；加表、改字段只改 `models.py`；两者互不影响。
- 注意：`engine` 属于进程级单例，不要在函数内部反复 `create_async_engine`，否则会创建多个连接池。
- 原文此处 `__init__.py` 写的是 `from .database import Base, get_session`，但示例代码中 `Base` 实际定义在 `models.py` 中，按代码应改为 `from .models import Base`（原文前后不一致）。

**示例**：
```python
# app/db/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine(
    "mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4",
    echo=True,
)
session_factory = async_sessionmaker(engine)

async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```

**输出/结论**：一个包内再按「技术职责」分文件，是「高内聚、低耦合」在目录结构上的具体表现。

### 考点8：schemas 包与 ai 包（Pydantic 模型、AI 客户端与提示词）

**定义**：`app/schemas` 集中存放 FastAPI 使用的 Pydantic 模型；`app/ai` 集中存放与大模型交互的基础信息（客户端实例、系统提示词）。

**要点**：
- `schemas/schemas.py` 存放三类模型：
  - `ApiResponse`：统一响应结构（`code` / `message` / `data`），字段带默认值，便于只传部分字段。
  - `CreateSessionModel`：创建会话的请求体（`nick_name`、`nature`）。
  - `ChatRequestModel`：对话请求体（`session_name`、`message`、`nick_name`、`nature`）。
- `schemas/__init__.py` 再导出并写 `__all__`。
- `ai/config.py` 存放：`client = OpenAI(api_key=..., base_url="https://api.deepseek.com")` 与 `SYSTEM_PROMPT` 提示词模板（用 `%s` 占位昵称与性格，使用时 `SYSTEM_PROMPT % (nick_name, nature)`）。
- 把提示词与客户端抽出的意义：提示词是可调优的「配置」，不应散落在业务函数里；客户端是全局单例，不应重复创建。
- 工具函数（如 `generate_session_name()` 生成 `%Y-%m-%d_%H-%M-%S` 格式的会话名）抽到 `app/utils`。
- 拆分后必须同步修改 `main.py` 的导入语句，否则仍指向旧位置会报 `ImportError`。

**示例**：
```python
# app/schemas/schemas.py
from typing import Any
from pydantic import BaseModel

class ApiResponse(BaseModel):
    code: int = 200
    message: str = "操作成功"
    data: Any = None

class CreateSessionModel(BaseModel):
    nick_name: str
    nature: str

class ChatRequestModel(BaseModel):
    session_name: str
    message: str
    nick_name: str
    nature: str
```

**输出/结论**：`schemas` 管「进出接口的数据形状」，`ai` 管「与大模型交互的配置」，`utils` 管「无状态工具函数」，三者都不含业务路由逻辑。

### 考点9：路由的本质与 APIRouter 的定位

**定义**：路由（Route）本质上是一种映射关系，把客户端发来的 HTTP 请求（URL + 请求方法）映射到后端对应的处理函数。`APIRouter` 是 FastAPI 官方推荐的「路由组织器」，用于把不同功能的接口拆分到独立文件，最后再整合到主应用。

**要点**：
- 路由示例：`GET /api/sessions` → 获取会话列表的函数（路由函数）。
- 在子模块中直接写 `@app.get(...)` 会报错，因为子模块里没有 `app` 这个 FastAPI 实例（`NameError: name 'app' is not defined`）。这正是需要 `APIRouter` 的原因。
- `APIRouter` 拥有与主 `FastAPI` 实例几乎完全相同的功能：路径操作、依赖注入、响应模型、标签等；区别是它只负责「组织和管理路由」，不负责启动服务器。
- 可以把它理解为「迷你版的 FastAPI 类」。
- 用法两步：
  1. 创建路由对象：`router = APIRouter(prefix="/前缀", tags=["标签"])`；
  2. 主应用包含路由：`app.include_router(router)`。
- `prefix`：把该模块所有接口路径的公共前缀提取出来统一声明（如 `/api`），子路由里只写剩余路径（如 `/presets`），最终拼接为 `/api/presets`。
- `tags`：给接口打标签，便于在自动生成的接口文档中分组展示。

**示例**：
```python
from fastapi import APIRouter, Depends

router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

@router.get("/presets", summary="伴侣预设信息预览")
async def load_presets(session=Depends(get_session)):
    ...
```

**输出/结论**：`APIRouter` 只改变「路由注册在谁身上」，不改变路由函数本身的写法与行为。

### 考点10：主应用 include_router 与命名一致性问题

**定义**：各子模块定义好 `APIRouter` 后，必须在入口 `main.py` 中通过 `app.include_router(...)` 把它们挂到主应用上，`uvicorn` 启动的始终是 `main.py` 里的 `app`。

**要点**：
- 一个模块一个 router，按业务拆分：`presets.py`、`sessions.py`、`chat.py`。
- `main.py` 中逐个 `include_router`，顺序不影响功能（路径不冲突时）。
- 建议在 `app/routers/__init__.py` 中统一导出，主应用只写一行导入。
- 原文命名前后不一致：子模块中变量名是 `router`，而 `main.py` 中写的是 `from app.routers.chat import chat_router`、`from app.routers import presets_router, chat_router, sessions_router`。二者必须对应，否则导入报错。两种解决方式：
  1. 子模块直接命名为 `presets_router` / `sessions_router` / `chat_router`；
  2. 在 `routers/__init__.py` 中用 `as` 起别名再导出（原文未给出该文件内容）。
- 路由拆分后，全局异常处理器、`lifespan`、静态文件挂载仍留在 `main.py`，因为它们作用于整个应用而非单个模块。

**示例**：
```python
# app/routers/__init__.py（原文未给出，为统一命名补充）
from .presets import router as presets_router
from .sessions import router as sessions_router
from .chat import router as chat_router

__all__ = ["presets_router", "sessions_router", "chat_router"]
```

```python
# main.py
from fastapi import FastAPI
from app.routers import presets_router, sessions_router, chat_router

app = FastAPI(title="AI智能伴侣")
app.include_router(presets_router)
app.include_router(sessions_router)
app.include_router(chat_router)
```

**输出/结论**：`include_router` 是「拼图」动作；拼图前必须保证「拼图块的名字」与「引用的名字」一致，这是重构后最常见的低级错误。

### 考点11：FastAPI 生命周期（lifespan）要解决什么问题

**定义**：FastAPI 的生命周期（Lifespan）指应用从启动到关闭的整个过程。可以在两个关键时机执行自定义代码：启动时（Startup，开始接收请求之前）与关闭时（Shutdown，停止接收请求之后）。

**要点**：
- 重构前的写法是把 `create_async_engine()` 与 `async_sessionmaker()` 直接写在 `database.py` 的模块顶层，由此产生三个问题：
  1. 模块被 `import` 时就创建引擎与连接池，**创建时机受导入顺序影响**；
  2. 导入发生在项目启动之前，此时建池属于**过早创建、浪费资源**；
  3. 连接池的释放在**进程退出时被强制释放**，时机太晚，无法优雅关闭。
- 目标：在项目「真正启动」时创建，在「真正关闭」时销毁。
- 实现方式：`FastAPI(lifespan=...)` 接收一个异步上下文管理器，该管理器用 `@asynccontextmanager` 装饰器创建。
- `yield` 之前的代码在启动时执行，`yield` 之后的代码在关闭时执行。
- 生命周期函数接收 `app: FastAPI` 参数，可在此访问应用级状态。

**示例**：
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    print("项目启动 ~ , 准备环境, 加载资源 ~")
    yield
    print("项目结束 ~ , 清理环境, 释放资源 ~")

app = FastAPI(title="AI智能伴侣", lifespan=start_and_stop)
```

**输出/结论**：`lifespan` 把「资源生死」与「进程生死」对齐，是连接池、缓存、消息队列等全局资源的标准初始化位置。

### 考点12：用 lifespan 管理数据库连接池（init_db / close_db）

**定义**：把引擎与会话工厂改为模块级变量（初值 `None`），提供 `init_db()` 在启动时创建、`close_db()` 在关闭时销毁，并在 `start_and_stop` 中分别调用。

**要点**：
- `database.py` 顶层只保留占位：`engine = None`、`session_factory = None`。
- `init_db()`：用 `global engine, session_factory` 声明后赋值，创建引擎与会话工厂。
- `close_db()`：先判断 `if engine:`，再 `await engine.dispose()` 释放连接池中的所有连接。
- `get_session()` 中读取的是模块级全局 `session_factory`，因此必须在 `init_db()` 之后调用；由于 `lifespan` 的启动段在接收请求之前执行，顺序天然得到保证。
- `main.py` 中：`await init_db()` → `yield` → `await close_db()`。
- `engine.dispose()` 是异步方法，必须 `await`（异步引擎）。
- 验证方式：启动项目时日志中出现建池信息，停止项目时出现连接池关闭信息，而不是在 `import` 时出现。

**示例**：
```python
# app/db/database.py
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = None
session_factory = None

async def init_db():
    global engine, session_factory
    engine = create_async_engine(
        "mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4",
        echo=True,
    )
    session_factory = async_sessionmaker(engine)

async def close_db():
    if engine:
        await engine.dispose()

async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```

```python
# main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import init_db, close_db
from app.routers import presets_router, sessions_router, chat_router

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    await init_db()      # 启动：建引擎、建连接池
    yield
    await close_db()     # 关闭：销毁连接池

app = FastAPI(title="AI智能伴侣", lifespan=start_and_stop)
app.include_router(presets_router)
app.include_router(sessions_router)
app.include_router(chat_router)
```

**输出/结论**：连接池的创建/销毁时机从「import 时 / 进程退出时」变为「启动时 / 关闭时」，资源使用更精确，也不会因导入顺序产生副作用。

## 三、代码模板库

### 模板1：重构后的项目目录树（背下来）

```text
ai_partner/
├── app/
│   ├── __init__.py
│   ├── ai/                 # AI 交互基础信息
│   │   ├── __init__.py
│   │   └── config.py       # client、SYSTEM_PROMPT
│   ├── db/                 # 数据库
│   │   ├── __init__.py     # 对外导出
│   │   ├── database.py     # engine、session_factory、get_session
│   │   └── models.py       # Base、AiPreset、AiSession、AiMessage
│   ├── routers/            # 路由
│   │   ├── __init__.py
│   │   ├── presets.py
│   │   ├── sessions.py
│   │   └── chat.py
│   ├── schemas/            # Pydantic 模型
│   │   ├── __init__.py
│   │   └── schemas.py
│   └── utils/              # 工具函数
│       ├── __init__.py
│       └── utils.py        # generate_session_name
├── static/                 # 前端静态资源
└── main.py                 # 入口：app、lifespan、异常处理、include_router
```

### 模板2：通用资源依赖（Depends + yield 三段式）

```python
async def get_session():
    session = session_factory()
    try:
        yield session              # 交给路由函数
    except Exception:
        await session.rollback()   # 出错回滚
        raise                      # 不吞异常
    finally:
        await session.close()      # 必定关闭

# 使用
@router.get("/items")
async def list_items(session: AsyncSession = Depends(get_session)):
    result = await session.execute(select(AiPreset))
    return result.scalars().all()
```

### 模板3：app/db/__init__.py（包对外暴露）

```python
# 定义对外暴露的功能（简化外部导入）
from .database import get_session, init_db, close_db
from .models import Base, AiPreset, AiSession, AiMessage

# 控制 import * 的导入行为
__all__ = [
    "get_session", "init_db", "close_db",
    "Base", "AiPreset", "AiSession", "AiMessage",
]
```

### 模板4：app/routers/presets.py（一个业务一个 router）

```python
import logging
from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiPreset
from app.schemas import ApiResponse

router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

@router.get("/presets", summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session)) -> ApiResponse:
    logging.info("获取伴侣预设信息列表")
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    presets_list = jsonable_encoder(result.scalars().all())
    return ApiResponse(code=200, message="伴侣预设模板文件加载成功~!", data=presets_list)
```

### 模板5：main.py（路由装配 + 全局异常 + lifespan）

```python
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.db import init_db, close_db
from app.routers import presets_router, sessions_router, chat_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
)

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    await init_db()
    yield
    await close_db()

app = FastAPI(title="AI智能伴侣", version="V1.0", lifespan=start_and_stop)
app.include_router(presets_router)
app.include_router(sessions_router)
app.include_router(chat_router)

@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(content={"code": 500, "message": "服务器内部错误"})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

### 模板6：lifespan 最小验证程序（观察启动/关闭执行顺序）

```python
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    print(">>> 项目启动：加载资源")
    yield
    print(">>> 项目关闭：释放资源")

app = FastAPI(lifespan=start_and_stop)

@app.get("/ping")
def ping():
    return {"msg": "pong"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
```

## 四、典型题与标准答案

### 题1（简答）
**问**：什么是依赖注入？FastAPI 的 `Depends` 解决了什么问题？
**答**：依赖注入是一种「声明所需资源、由框架负责提供」的设计方式。FastAPI 的 `Depends` 在路由处理函数执行前自动调用依赖函数，把其返回值注入到对应参数，并在请求结束后执行依赖函数中 `yield` 之后的清理逻辑。它解决了每个接口重复编写「获取 session、关闭 session」的问题，把资源获取与业务逻辑分离，避免漏关资源，并使全局改造只需改一处。

### 题2（简答）
**问**：`return` 与 `yield` 的区别是什么？为什么依赖函数要用 `yield`？
**答**：`return` 返回后函数立即结束，所有局部变量销毁，函数状态为「死亡」；`yield` 返回后函数暂停，保留全部局部变量和当前执行位置，函数状态为「挂起」，下次被恢复时从 `yield` 处继续执行。依赖函数用 `yield` 是为了在同一个函数里写出「前半段准备资源、后半段释放资源」，框架可以在 `yield` 处暂停、先用资源执行业务、结束后再回来执行清理。

### 题3（代码）
**问**：写出管理数据库 Session 的依赖函数，要求业务异常时回滚、无论如何都关闭会话。
**答**：
```python
async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```
`raise` 不可省略，否则异常被吞掉，调用方与全局异常处理器都收不到错误。

### 题4（简答）
**问**：描述 `Depends(get_session)` 从请求到响应的完整执行流程。
**答**：① 请求到达接口路径；② FastAPI 解析到参数声明了 `Depends(get_session)`，先调用 `get_session()`；③ 该函数执行到 `yield session`，产出 Session 对象并挂起；④ FastAPI 把 Session 注入到路由函数的同名参数；⑤ 路由函数开始执行业务逻辑；⑥ 路由函数返回后，回到 `yield` 处继续执行 `finally` 中的 `session.close()`，若期间发生异常则先 `rollback()` 再 `raise`。

### 题5（简答）
**问**：项目重构前存在哪三个问题？
**答**：① 可读性差——单文件包含大量不相关内容，定位困难；② 职责混乱——FastAPI 实例、日志、Pydantic 模型、提示词、AI 客户端、工具函数、路由、启动代码混在一起；③ 协作冲突——多人同时修改同一文件，版本冲突频繁。解决方式是按职责把项目拆分为多个模块或包。

### 题6（简答）
**问**：拆分模块与拆分包有什么区别？各自适用什么场景？
**答**：拆分模块是把一个大 py 文件按职责拆成若干平铺的 py 文件（如 `config.py`、`database.py`、`models.py`、`router.py`、`main.py`），实现简单，但容易出现「模块膨胀」，例如 `models.py` 模型一多就难维护；拆分包是用文件夹把相关模块归类（如 `app/db`、`app/schemas`、`app/ai`、`app/routers`），可维护性与扩展性更好。平铺模块适合一次性脚本，包结构适合持续演进的项目；两者不互斥，实际常先按模块拆，不够用再升级为包结构。

### 题7（简答）
**问**：`__init__.py` 有什么作用？`from .database import get_session` 中的 `.` 表示什么？
**答**：`__init__.py` 用于标记该目录是一个 Python 包、描述包的信息、定义对外暴露的功能以简化外部导入（如 `from app.db import get_session`），并可通过 `__all__` 控制 `import *` 的行为。`.` 表示当前目录（当前包），即从同包下的 `database.py` 模块中导入。

### 题8（代码）
**问**：写出 `presets.py` 中使用 `APIRouter` 的完整代码，要求前缀为 `/api`、标签为「伴侣预设信息」。
**答**：
```python
from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session, AiPreset
from app.schemas import ApiResponse

router = APIRouter(prefix="/api", tags=["伴侣预设信息"])

@router.get("/presets", summary="伴侣预设信息预览")
async def load_presets(session: AsyncSession = Depends(get_session)) -> ApiResponse:
    result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
    return ApiResponse(code=200, message="加载成功", data=jsonable_encoder(result.scalars().all()))
```
最终访问路径为 `/api` + `/presets` = `/api/presets`。

### 题9（分析）
**问**：把路由函数拆到 `presets.py` 后，代码报 `NameError: name 'app' is not defined`，原因是什么？如何解决？
**答**：因为子模块中没有创建 `FastAPI` 实例，`app` 只存在于 `main.py` 中，直接在子模块写 `@app.get(...)` 时 `app` 未定义。解决办法是使用 `APIRouter`：在子模块中 `router = APIRouter(prefix="/api", tags=[...])`，路由装饰器改为 `@router.get(...)`，然后在 `main.py` 中 `app.include_router(router)` 把子路由挂到主应用上。

### 题10（简答）
**问**：`APIRouter` 的 `prefix` 与 `tags` 分别有什么作用？
**答**：`prefix` 是路径前缀，把该模块所有接口路径的公共部分（如 `/api`）提取出来统一声明，子路由只写剩余部分，最终路径由前缀与子路径拼接而成，减少重复、便于整体调整；`tags` 是接口标签，用于在自动生成的接口文档中把同一业务的接口分组展示，便于阅读与调试。

### 题11（简答）
**问**：为什么要把引擎和连接池的创建从模块顶层移到 `lifespan` 中？
**答**：写在模块顶层会在模块被 `import` 时就创建引擎与连接池，导致：① 创建时机受导入顺序影响；② 项目尚未启动就建池，可能浪费资源；③ 连接池只能等进程退出时被强制释放，时机太晚、无法优雅关闭。移到 `lifespan` 后，创建发生在应用启动、开始接收请求之前，销毁发生在应用停止接收请求之后，资源生死与项目生死对齐。

### 题12（代码）
**问**：用 `@asynccontextmanager` 写一个 lifespan，启动时调用 `init_db()`、关闭时调用 `close_db()`，并挂到 FastAPI 上。
**答**：
```python
from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.db import init_db, close_db

@asynccontextmanager
async def start_and_stop(app: FastAPI):
    await init_db()     # yield 之前：启动时执行
    yield
    await close_db()    # yield 之后：关闭时执行

app = FastAPI(title="AI智能伴侣", lifespan=start_and_stop)
```

### 题13（代码）
**问**：写出改造后的 `database.py`，要求引擎在启动时才创建，并提供销毁连接池的方法。
**答**：
```python
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = None
session_factory = None

async def init_db():
    global engine, session_factory
    engine = create_async_engine(
        "mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4",
        echo=True,
    )
    session_factory = async_sessionmaker(engine)

async def close_db():
    if engine:
        await engine.dispose()

async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
```
`init_db` 中用 `global` 是为了把新对象赋给模块级变量，供 `get_session` 读取；`close_db` 中必须判空，并 `await engine.dispose()` 释放池内连接。

### 题14（综合）
**问**：重构后 `main.py` 还应该保留哪些内容？为什么这些不拆出去？
**答**：`main.py` 保留：FastAPI 实例创建、`lifespan` 定义、`include_router` 路由装配、全局异常处理器 `@app.exception_handler(Exception)`、日志基础配置、静态文件挂载与 `uvicorn.run` 启动代码。这些内容都作用于「整个应用」而非某个业务模块：异常处理器与 lifespan 是应用级钩子，路由装配是应用级拼装动作，启动代码是进程入口；若拆到子模块会造成循环导入或职责倒置。

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 子模块里继续写 `@app.get(...)` | 改用 `router = APIRouter(...)` 与 `@router.get(...)`，再 `include_router` |
| 依赖函数只 `yield` 不写 `finally` | 释放逻辑必须放 `finally`，保证异常时也执行 |
| `except` 里 `rollback()` 后不 `raise` | 必须 `raise` 重新抛出，否则异常被吞、前端收到假成功 |
| `yield` 之后写业务代码，以为会被执行 | `yield` 之后是清理段，业务逻辑应在使用方的路由函数里 |
| 依赖函数写成 `return session` | 必须 `yield`，`return` 无法在请求结束后执行清理 |
| `prefix` 与子路径都写 `/api` | 前缀只写一次，子路由写剩余部分，避免出现 `/api/api/presets` |
| 子模块变量名 `router`，`main.py` 导入 `chat_router` | 名称必须一致：统一改名为 `*_router`，或在 `__init__.py` 用 `as` 别名导出 |
| 只写 `include_router` 却忘了导入 | `main.py` 需同时完成 import 与 `include_router` 两步 |
| `engine.dispose()` 忘记 `await` | 异步引擎的 `dispose()` 是协程，必须 `await` |
| `init_db()` 中不给 `global` 赋值 | 必须 `global engine, session_factory`，否则只创建了局部变量 |
| `close_db()` 不判断 `engine` 是否为 `None` | 先 `if engine:` 再 `dispose()`，避免启动失败时关闭阶段二次报错 |
| 把 `lifespan` 函数当普通函数直接调用 | 交给 `FastAPI(lifespan=...)` 注册，由框架在启动/关闭时调用 |
| 把 Pydantic 模型留在 `main.py` 供 router 导入 | 抽到 `app/schemas`，否则 router 反向依赖 main 造成循环导入 |
| 认为 `Base` 在 `database.py` 里 | 原文示例中 `Base` 定义在 `models.py`，`__init__.py` 应从 `.models` 导入（原文此处写法与代码不一致） |
| 拆分后忘记同步修改 `main.py` 的导入路径 | 改为 `from app.db import ...`、`from app.schemas import ...` 等新路径 |

## 六、一句话记忆卡

- `Depends`：我只声明「要什么」，框架负责「怎么拿、怎么还」。
- 依赖三段式：`try: yield` → `except: rollback + raise` → `finally: close`。
- `return` 是关门走人，`yield` 是把东西递出去、人还留在屋里。
- `Depends` 执行序：先跑依赖到 `yield` → 注入 → 跑路由 → 回来跑 `finally`。
- 重构三问题：可读性差、职责混乱、协作冲突。
- 拆分两方式：平铺模块（脚本级）vs 包结构（项目级），可先模块后升级为包。
- `__init__.py` 三件事：标记包、对外导出、用 `__all__` 控制 `import *`。
- 相对导入：`from .database import x`，`.` 就是当前目录。
- 分层口诀：`db` 管数据、`schemas` 管形状、`ai` 管模型配置、`routers` 管接口、`main` 管装配。
- 路由本质：URL + 方法 → 处理函数的映射。
- `APIRouter`：迷你版 FastAPI，能注册路由、不能启动服务。
- 路由两步：`router = APIRouter(prefix, tags)`，`app.include_router(router)`。
- `prefix` 管公共前缀，`tags` 管文档分组。
- 子模块 `@app` 报 NameError，是因为 `app` 只在 `main.py` 里。
- 生命周期：`lifespan` = 启动钩子 + 关闭钩子。
- `@asynccontextmanager`：`yield` 之前启动执行，`yield` 之后关闭执行。
- 连接池生死：`init_db()` 里建，`close_db()` 里 `await engine.dispose()`。
- 顶层建池的三大罪：时机受导入顺序影响、启动前就建、退出时才释放。
