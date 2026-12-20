# day12 SQLAlchemy 与 ORM 数据库操作

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/Hp0UwQrfai59TwkensMcfPqZnBc
> 一句话主旨：用 ORM 把「表/字段/行」映射成「类/属性/对象」，通过 engine + Session 五步套路，在 Python 代码里完成数据库的增删改查，并把《AI 智能伴侣》从文件存储改造为 MySQL 存储。

## 一、知识地图

- 1.1 SQLAlchemy 是什么：Python 数据库工具库 + ORM 框架
- 1.2 ORM 思想：表↔类、字段↔属性、行↔对象
- 1.3 五步固定套路：装依赖 → 建引擎 → 建模型类 → 建 Session → 增删改查
- 1.4 create_engine 与数据库连接串格式
- 1.5 数据库连接池：为什么要用、四个核心参数
- 1.6 声明式模型：`DeclarativeBase` / `Mapped` / `mapped_column`
- 1.7 Session 与会话工厂 `sessionmaker` / `async_sessionmaker`
- 1.8 新增：`session.add()` + `session.commit()`
- 1.9 查询：`select()` → `execute()` → `one()/all()/scalars()/mappings()`
- 1.10 条件查询：`where()` / `and_()` / `or_()` / `like()` / `in_()`
- 1.11 排序与分页：`order_by()` / `limit()` / `offset()`
- 1.12 修改：`update().values()` 与「查出来改属性」两种方式
- 1.13 删除：`delete().where()`，含批量删除
- 1.14 异步改造：`aiomysql` + `create_async_engine` + `async_sessionmaker`
- 1.15 案例落地：把伴侣预设、会话、消息三类接口改为读写数据库

## 二、核心考点详解

### 考点1：SQLAlchemy 是什么，ORM 思想如何映射

**定义**：SQLAlchemy 是 Python 中功能强大的数据库工具库，同时也是一个 ORM（Object Relational Mapping，对象关系映射）框架。开发者可以用「操作对象」的方式处理数据库的增删改查，从而大幅减少手写 SQL 的重复工作。

**要点**：
- ORM 的核心是把两个世界的概念一一对应，共三对映射：

| 数据库世界 | Python 世界 |
|---|---|
| 表（Table） | 类（Class） |
| 字段（Column） | 属性（Attribute） |
| 行（Row） | 对象（Object） |

- 一个类对应一张表；类的一个实例对应表里的一行；实例的属性对应行的字段值。
- 写 Python 代码，由框架负责翻译成 SQL 并执行，查询结果再自动封装成对象。
- 例：`select(AiMessage)` 会被翻译为 `SELECT id, session_id, role, content, create_time FROM ai_message`。

**示例**：
```python
from sqlalchemy import select

# 面向对象写法：查询 AiMessage 表的所有行
stmt = select(AiMessage)
# 等价 SQL：SELECT id, session_id, role, content, create_time FROM ai_message
```

**输出/结论**：ORM 不是「不用 SQL」，而是「不手写 SQL」；SQL 由框架按对象操作自动生成，因此排查问题时仍要能反推生成的 SQL（打开 `echo=True` 即可看到）。

### 考点2：create_engine 与数据库连接串格式

**定义**：`create_engine()` 用于创建 SQLAlchemy 引擎（Engine），由它统一管理数据库连接、连接池与配置信息。整个项目通常只创建一个引擎。

**要点**：
- 连接串标准格式：`数据库类型+数据库驱动://用户名:密码@主机名:端口号/数据库名`
- MySQL + pymysql 驱动：`mysql+pymysql://root:1234@localhost:3306/db02`
- 需要指定字符集时追加查询参数：`?charset=utf8mb4`
- MySQL + 异步驱动 aiomysql：`mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4`
- `echo=True` 会把连接产生的 SQL 语句输出到日志，便于调试；生产环境一般设 `False`。
- 密码中若含 `@`、`:` 等特殊字符需要转义（原文未展开）。

**示例**：
```python
from sqlalchemy import create_engine

engine = create_engine(
    "mysql+pymysql://root:1234@localhost:3306/db02?charset=utf8mb4",
    echo=True,          # True：打印生成的 SQL；False：不打印
)
```

**输出/结论**：连接串四段必须齐全——`数据库+驱动`、`用户名:密码`、`主机:端口`、`数据库名`；漏掉驱动名（只写 `mysql://`）或写错驱动都会在首次连接时报错。

### 考点3：数据库连接池及四个核心参数

**定义**：连接池是「提前创建好一批连接，放在池子里，用完不销毁而是归还，下次继续复用」的机制。存放连接的池子就叫连接池。

**要点**：
- 为什么需要连接池：一次新建连接要经历三步高开销操作——
  1. 基于 TCP 三次握手确认连接建立；
  2. 发送认证请求，校验用户名密码；
  3. MySQL 服务端为该连接分配内存、线程等资源。
- 连接池把这些开销从「每次请求」降为「只发生一次」，显著提升性能。
- SQLAlchemy **默认就已启用连接池**，`create_engine()` 时底层自动使用，无需额外代码。
- 四个常用参数：

| 参数 | 含义 | 类比 |
|---|---|---|
| `pool_size=5` | 核心连接数，常驻池中，用完自动归还 | 有编制的正式员工 |
| `max_overflow=10` | 溢出连接数，超出核心数时临时创建，用完即关 | 临时工 |
| `pool_recycle=3600` | 连接最大存活秒数，超时销毁重建，避免 MySQL 主动断开导致连接失效 | 定期换新 |
| `pool_pre_ping=True` | 每次取连接前先探活，失效则丢弃重连 | 用前先试一下 |

- 默认值：`pool_size=5`、`max_overflow=10`、`pool_recycle=-1`（表示永久有效）。项目有特殊需求时才显式配置。

**示例**：
```python
from sqlalchemy import create_engine

engine = create_engine(
    "mysql+pymysql://root:1234@localhost:3306/db02?charset=utf8mb4",
    echo=True,
    pool_size=5,          # 核心连接数
    max_overflow=10,      # 溢出连接数
    pool_recycle=3600,    # 连接最长存活 3600 秒
    pool_pre_ping=True,   # 取连接前探活
)
```

**输出/结论**：最大并发连接数约为 `pool_size + max_overflow = 15`；`pool_recycle` 必须小于 MySQL 的 `wait_timeout`，否则会取到被服务端单方面关闭的死连接。

### 考点4：声明模型基类与模型类（表↔类）

**定义**：模型类是把一张数据库表映射为 Python 类的声明式写法。基类统一继承 `DeclarativeBase`，子类通过 `__tablename__` 指定映射的表，通过 `mapped_column` 描述字段。

**要点**：
- 固定书写格式：
  `属性名: Mapped[Python 类型] = mapped_column(SQLAlchemy 类型, 约束..., comment='注释')`
- `__tablename__`：指定当前类映射哪张表，必填。
- `Mapped[...]` 里写 **Python 侧**类型（`int` / `str` / `datetime`）。
- `mapped_column()` 里写 **数据库侧**信息：字段类型、是否主键、是否自增、是否允许为空、是否唯一、默认值、注释。
- 常见类型对照：`int ↔ Integer`、`str ↔ String(n)`、`datetime ↔ DateTime`。
- 属性名必须与表中列名一致，否则映射不到。
- `__repr__` 不是必需，但打印查询结果时可读性更好。

**示例**：
```python
from datetime import datetime
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class AiMessage(Base):
    __tablename__ = "ai_message"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    session_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="会话id")
    role: Mapped[str] = mapped_column(String(20), nullable=False, comment="角色")
    content: Mapped[str] = mapped_column(String(500), nullable=False, comment="消息内容")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="创建时间")

    def __repr__(self):
        return f"<AiMessage(id={self.id}, role={self.role}, content={self.content})>"
```

**输出/结论**：模型类只负责「描述表结构」，不负责建表也不负责连接；真正执行读写的是 Session。`nullable=False` 对应 SQL 的 `not null`，`unique=True` 对应 `unique`，`default=` 是 Python 侧默认值。

### 考点5：Session 与 sessionmaker 会话工厂

**定义**：Session 是操作数据库的会话对象，也是**事务边界**：增删改查都要在 Session 中发起，每次数据变更由 SQLAlchemy 自动维护一个事务，必须 `commit()` 才真正落库。`sessionmaker` / `async_sessionmaker` 是生产 Session 的「会话工厂」。

**要点**：
- 两种获取方式：
  1. 直接实例化：`Session(engine)`，每次用都新建，适合入门与脚本；
  2. 会话工厂：`session_factory = sessionmaker(engine)`（异步为 `async_sessionmaker(engine)`），调用 `session_factory()` 得到 Session。
- 项目推荐会话工厂：可预配置参数、统一管理、避免每处重复传参。
- Session 用完必须释放：`session.close()`；用 `with Session(engine) as session:` 可自动关闭。
- 未 `commit()` 的变更不会写入数据库；`rollback()` 撤销当前事务。
- `Session` 不是线程安全的，一个请求/一个任务使用一个 Session（原文未展开，属通用约束）。
- `expire_on_commit` 参数（**原文未展开**，补充背景）：`sessionmaker` / `async_sessionmaker` 支持该参数，默认 `True`，即 `commit()` 后对象的属性会过期，再次访问会触发一次重新查询；异步场景中 commit 后再访问属性可能因隐式 IO 报错，故常设为 `False`。原文示例均未显式设置该参数。

**示例**：
```python
from sqlalchemy.orm import Session

# 方式一：with 自动关闭
with Session(engine) as session:
    session.add(AiMessage(session_id=1, role="user", content="哈哈哈？", create_time=datetime.now()))
    session.commit()

# 方式二：手动关闭
session = Session(engine)
try:
    session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
    session.commit()
finally:
    session.close()
```

**输出/结论**：`Session(engine)` 本身不会立刻建立数据库连接，真正执行语句时才从连接池取连接；`with` 退出时自动 `close()`，连接归还池中而不销毁。

### 考点6：新增数据（add + commit）

**定义**：新增一条记录 = 用模型类构造一个对象 → 交给 Session 的 `add()` 登记 → `commit()` 提交事务。

**要点**：
- `session.add(obj)`：把一个待插入对象加入 Session（此时仅处于 pending 状态，未发 SQL）。
- `session.commit()`：提交事务，此时才真正执行 INSERT。
- 主键自增时，`commit()` 后对象的 `id` 会被回填。
- 一次 `commit()` 可提交多个 `add()`，属于同一事务，要么全成功要么全失败。
- 忘记 `commit()` 是最常见的「代码没报错但数据库没数据」的原因。

**示例**：
```python
with Session(engine) as session:
    session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
    session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))
    session.commit()
```

**输出/结论**：两条记录在同一个事务中提交；若第二条违反非空约束，则两条都不会入库。

### 考点7：查询骨架与结果取值（one / all / scalars / mappings）

**定义**：SQLAlchemy 2.0 风格查询由三步组成：`select()` 构建语句 → `session.execute()` 执行 → 用结果方法取数据。

**要点**：
- `select(AiMessage)`：查全部字段，结果按模型对象封装。
- `select(AiMessage.role, AiMessage.content)`：只查指定字段，结果按元组封装。
- `session.execute(stmt)` 返回 Result 对象，需再取值：
  - `.one()`：结果**有且仅有一条**，返回单条；0 条或多条都抛异常。
  - `.one_or_none()`：0 条返回 `None`，多条抛异常。
  - `.all()`：返回列表，0 条返回空列表。
  - `.scalars()`：把每行「扁平化」为第一个元素，查模型时得到对象，查单列时得到值。
  - `.mappings()`：把每行转成字典（RowMapping），可按列名取值，便于直接返回 JSON。
- `first()` 属于 1.x 的 `session.query()` 旧风格（原文未展开）；原文全部使用 2.0 的 `select()` 写法。
- 注意 `await` 只作用于紧跟其后的表达式，异步下不能写成 `await session.execute(...).scalars().all()`。

**示例**：
```python
from sqlalchemy import select

with Session(engine) as session:
    # 1) 单条：one()
    stmt1 = select(AiMessage).where(AiMessage.id == 1)
    print(session.execute(stmt1).one())        # 元组形式，元素是 AiMessage 对象

    # 2) 单条取对象：scalars().one()
    msg = session.execute(stmt1).scalars().one()
    print(msg.role, msg.content)

    # 3) 多条：scalars().all()
    stmt2 = select(AiMessage).where(AiMessage.content.like("%你好%"))
    for m in session.execute(stmt2).scalars().all():
        print(m)

    # 4) 指定字段：元组下标取值
    stmt3 = select(AiMessage.role, AiMessage.content)
    for row in session.execute(stmt3).all():
        print(row[0], row[1])

    # 5) 字典形式：mappings()
    stmt4 = select(AiMessage.role, AiMessage.content)
    for row in session.execute(stmt4).mappings().all():
        print(row.get("role"), row.get("content"))
```

**输出/结论**：查模型 → 用 `scalars()` 拿对象最方便；需要返回 JSON / 按列名取值 → 用 `mappings()`；确定只有一条 → `one()`，不确定 → `one_or_none()`。

### 考点8：条件查询（where / and_ / or_ / like / in_）

**定义**：`where()` 用于给 `select()` 附加过滤条件，条件本身用「面向对象」的方式书写，如 `AiMessage.id == 1`。

**要点**：
- 单条件：`select(AiMessage).where(AiMessage.id == 1)`
- 模糊匹配：`AiMessage.content.like("%好%")`，`%` 为通配符。
- 多条件 AND 两种写法：
  1. `where()` 中逗号分隔多个条件，**默认就是 and**；
  2. 显式使用 `and_(cond1, cond2)`，需 `from sqlalchemy import and_`。
- 多条件 OR：`or_(cond1, cond2)`，需 `from sqlalchemy import or_`。
- 集合匹配：`AiMessage.id.in_([7, 11])`。
- 注意是 `==`（Python 运算符重载），不是 SQL 的 `=`；写成 `=` 会变成赋值语句直接报错。

**示例**：
```python
from sqlalchemy import select, and_, or_

with Session(engine) as session:
    # 单条件
    one = session.execute(select(AiMessage).where(AiMessage.id == 1)).scalars().one()

    # 模糊
    like_rs = session.execute(select(AiMessage).where(AiMessage.content.like("%好%"))).scalars().all()

    # 多条件 AND：逗号写法
    and_rs1 = session.execute(
        select(AiMessage).where(AiMessage.session_id == 1, AiMessage.role == "user")
    ).scalars().all()

    # 多条件 AND：and_ 写法
    and_rs2 = session.execute(
        select(AiMessage).where(and_(AiMessage.session_id == 1, AiMessage.role == "user"))
    ).scalars().all()

    # 多条件 OR
    or_rs = session.execute(
        select(AiMessage).where(or_(AiMessage.session_id == 1, AiMessage.role == "user"))
    ).scalars().all()

    # IN
    in_rs = session.execute(select(AiMessage).where(AiMessage.id.in_([7, 11]))).scalars().all()
```

**输出/结论**：多条件「与」优先用逗号写法（简洁），需要「或」或混合逻辑时用 `and_()` / `or_()` 显式组合。

### 考点9：排序查询与分页查询

**定义**：`order_by()` 指定排序字段与方向；分页由 `limit()`（取几条）与 `offset()`（跳过几条）两个方法配合完成。

**要点**：
- 升序：`order_by(AiMessage.sort_order.asc())`；降序：`order_by(AiMessage.create_time.desc())`。
- 多字段排序：逗号分隔，先按第一个排，第一个相同再按第二个排。
- `limit(n)`：最多返回 n 条。
- `offset(m)`：跳过前 m 条，从第 m+1 条开始（m 从 0 开始计数）。
- 分页公式：第 `page` 页、每页 `size` 条 → `limit(size).offset((page - 1) * size)`。
- 对应 SQL：`limit 4 offset 2` 等价于 MySQL 的 `limit 2, 4`（前一个数是偏移量，后一个数是条数）。

**示例**：
```python
from sqlalchemy import select

with Session(engine) as session:
    # 按创建时间降序，时间相同再按 id 降序
    stmt = select(AiMessage).order_by(AiMessage.create_time.desc(), AiMessage.id.desc())
    for m in session.execute(stmt).scalars().all():
        print(m)

    # 分页：跳过 2 条，取 4 条
    stmt_page = select(AiMessage).limit(4).offset(2)
    for m in session.execute(stmt_page).scalars().all():
        print(m)
```

**输出/结论**：无 `order_by` 的分页结果是「不确定顺序」的，分页必须配合稳定排序（通常加主键），否则翻页会重复或漏数据。

### 考点10：修改数据（update 与查改两种方式）

**定义**：修改有两种实现：① 直接用 `update()` 语句批量更新；② 先查出对象、修改属性、再 `commit()` 由 ORM 自动同步。

**要点**：
- 方式一 `update(Model).where(...).values(...)`：
  - `values()` 支持关键字传参：`values(content="你好", create_time=datetime.now())`
  - 也支持字典传参：`values({"content": "Hello", "create_time": datetime.now()})`
  - 特点：只访问一次数据库，适合**按条件批量更新**，性能更高。
- 方式二 查出对象改属性：
  - 用 `session.get(AiMessage, 1)` 按主键取一条（也可 `select().where().scalars().one()`）；
  - 直接给属性赋值，`commit()` 时 ORM 自动生成 UPDATE。
  - 特点：查一次 + 更新一次，共两次数据库交互，适合**单条记录更新**；好处是可先做业务校验。
- 两种方式都必须 `commit()`，否则不生效。

**示例**：
```python
from datetime import datetime
from sqlalchemy import update

with Session(engine) as session:
    # 方式一：批量/条件更新（关键字传参）
    session.execute(
        update(AiMessage).where(AiMessage.id == 1).values(content="你好", create_time=datetime.now())
    )
    # 方式一：字典传参
    session.execute(
        update(AiMessage).where(AiMessage.id == 3).values({"content": "Hello", "create_time": datetime.now()})
    )
    session.commit()

with Session(engine) as session:
    # 方式二：查出来改属性
    msg = session.get(AiMessage, 1)
    msg.content = "大家下午好"
    msg.create_time = datetime.now()
    session.commit()
```

**输出/结论**：批量改字段用 `update().values()`；需要读旧值做判断、或只改一条时用「查出来改属性」。

### 考点11：删除数据

**定义**：使用 `delete(Model).where(条件)` 构造删除语句，`session.execute()` 执行后 `commit()` 生效。

**要点**：
- 单条删除：`delete(AiMessage).where(AiMessage.id == 10)`
- 批量删除：`where(AiMessage.id.in_([7, 11]))`，或 `where(or_(AiMessage.id == 7, AiMessage.id == 11))`
- 全表删除：省略 `where`（危险，慎用；原文未展开）。
- 业务上存在主从关系时，要先删子表（消息）再删主表（会话），否则会留下孤儿数据。
- 同样必须 `commit()`。

**示例**：
```python
from sqlalchemy import delete

with Session(engine) as session:
    # 单条
    session.execute(delete(AiMessage).where(AiMessage.id == 10))
    # 批量
    session.execute(delete(AiMessage).where(AiMessage.id.in_([7, 11])))
    session.commit()
```

**输出/结论**：`delete` 直接作用于数据库，不经过对象，因此不会触发 ORM 的级联逻辑；需要级联删除时必须在业务代码中显式删两张表。

### 考点12：异步改造（aiomysql + create_async_engine + async_sessionmaker）

**定义**：数据库读写可能较耗时，为避免阻塞事件循环，项目中将同步驱动 `pymysql` 换成异步驱动 `aiomysql`，`create_engine` 换成 `create_async_engine`，`sessionmaker` 换成 `async_sessionmaker`。

**要点**：
- 依赖安装：`uv add sqlalchemy pymysql`（同步）；`uv add aiomysql cryptography`（异步）。
- 若安装失败，可改用 `uv add "sqlalchemy[asyncio]"`。
- 连接串驱动段改为 `mysql+aiomysql://`。
- 异步 Session 的所有 IO 方法都要 `await`：`await session.execute(...)`、`await session.commit()`、`await session.close()`、`await session.rollback()`。
- 结果处理仍是同步方法：先 `result = await session.execute(stmt)`，再 `result.scalars().all()`。
- 类型注解用 `AsyncSession`，需 `from sqlalchemy.ext.asyncio import AsyncSession`。
- 从文件存储迁移到数据库后，原「读文件/写文件」逻辑要替换为查表/写表。

**示例**：
```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

engine = create_async_engine(
    "mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4",
    echo=True,
)
session_factory = async_sessionmaker(engine)

async def load_presets():
    session = session_factory()
    try:
        result = await session.execute(select(AiPreset).order_by(AiPreset.sort_order.asc()))
        presets = result.scalars().all()   # 先 await 拿到结果，再取数据
        return presets
    finally:
        await session.close()
```

**输出/结论**：`await` 只作用于紧跟其后的第一个表达式，`session.execute()` 返回的是协程对象，协程对象没有 `scalars` 方法，因此必须分两步写。

### 考点13：案例改造——把三类接口从文件存储换成数据库

**定义**：在《AI 智能伴侣》项目中引入 `db.py`（引擎、模型、会话工厂），把预设列表、会话管理、AI 对话三类接口的数据来源由本地文件改为 MySQL 表 `ai_preset` / `ai_session` / `ai_message`。

**要点**：
- 三张表的分工：
  - `ai_preset`：伴侣预设（名称、昵称、性格、排序）。
  - `ai_session`：会话（会话名、昵称、性格、创建/更新时间）。
  - `ai_message`：消息（会话 id、角色 user/assistant、内容、时间）。
- 加载预设：`select(AiPreset).order_by(AiPreset.sort_order.asc())`，结果需 `jsonable_encoder()` 转成可序列化结构。
- 创建会话：会话名用 `datetime.now().strftime("%Y-%m-%d_%H-%M-%S")` 生成，`add` 后 `commit`。
- 加载指定会话：先按 `session_name` 查会话拿到 `id`，再按 `session_id` 查消息，最后组装成前端需要的字典。
- 删除会话：必须先查 `id`，然后**先删消息、再删会话**，同一次 `commit()` 提交。
- AI 对话：查历史消息 → 拼 `messages`（system + 历史 + 本轮 user）→ 调模型 → 把 user 与 assistant 两条消息写库 → 同步更新会话的昵称/性格/更新时间。
- 异步接口统一套路：取 session → `await execute` → 处理结果 → `await commit` → `await close`。

**示例**：
```python
@app.get("/api/presets", summary="获取伴侣预设信息")
async def load_presets():
    session = session_factory()
    sql1 = select(AiPreset).order_by(AiPreset.sort_order)
    message_rs = await session.execute(sql1)
    message_rs = message_rs.scalars().all()
    result = jsonable_encoder(message_rs)   # ORM 对象列表 -> JSON 可用结构
    await session.close()
    return ApiResponse(code=200, message="获取伴侣预设信息成功", data=result)
```

**输出/结论**：改造的关键不是 SQL 写法，而是「数据来源切换 + 异步 await + 会话资源释放」三件事同时到位；少任何一件都会出现数据不一致或连接泄漏。

## 三、代码模板库

### 模板1：同步版最小可运行 CRUD（可直接跑）

```python
# 依赖：uv add sqlalchemy pymysql
from datetime import datetime
from sqlalchemy import create_engine, Integer, String, DateTime, select, update, delete
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

# 1. 引擎（含连接池配置）
engine = create_engine(
    "mysql+pymysql://root:1234@localhost:3306/db02?charset=utf8mb4",
    echo=False,
    pool_size=5,
    max_overflow=10,
    pool_recycle=3600,
    pool_pre_ping=True,
)

# 2. 模型
class Base(DeclarativeBase):
    pass

class AiMessage(Base):
    __tablename__ = "ai_message"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    session_id: Mapped[int] = mapped_column(Integer, nullable=False, comment="会话id")
    role: Mapped[str] = mapped_column(String(20), nullable=False, comment="角色")
    content: Mapped[str] = mapped_column(String(500), nullable=False, comment="消息内容")
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="创建时间")

    def __repr__(self):
        return f"<AiMessage(id={self.id}, role={self.role}, content={self.content})>"

if __name__ == "__main__":
    with Session(engine) as session:
        # 增
        session.add(AiMessage(session_id=1, role="user", content="你好", create_time=datetime.now()))
        session.commit()

        # 查
        stmt = select(AiMessage).where(AiMessage.session_id == 1).order_by(AiMessage.create_time.desc())
        for m in session.execute(stmt).scalars().all():
            print(m)

        # 改
        session.execute(update(AiMessage).where(AiMessage.id == 1).values(content="你好呀"))
        session.commit()

        # 删
        session.execute(delete(AiMessage).where(AiMessage.id == 1))
        session.commit()
```

### 模板2：五步固定套路（背这一个就够）

```python
# ① 装依赖：uv add sqlalchemy pymysql
# ② 建引擎
engine = create_engine("mysql+pymysql://root:1234@localhost:3306/db02?charset=utf8mb4", echo=True)

# ③ 建模型基类 + 映射类
class Base(DeclarativeBase):
    pass

class AiMessage(Base):
    __tablename__ = "ai_message"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

# ④ 建会话（with 自动 close）
with Session(engine) as session:
    # ⑤ 操作 + 提交
    session.add(AiMessage(session_id=1, role="user", content="hi", create_time=datetime.now()))
    session.commit()
```

### 模板3：查询结果四种取法

```python
from sqlalchemy import select

with Session(engine) as session:
    stmt = select(AiMessage).where(AiMessage.session_id == 1)

    rows = session.execute(stmt).all()               # 列表，元素为 Row（元组）
    objs = session.execute(stmt).scalars().all()     # 列表，元素为 AiMessage 对象
    obj = session.execute(stmt).scalars().first()    # 第一条或 None（原文未使用，属常用补充）
    dicts = session.execute(
        select(AiMessage.role, AiMessage.content)
    ).mappings().all()                               # 列表，元素为字典
```

### 模板4：分页查询（可直接套用）

```python
from sqlalchemy import select

def page_query(session, page: int = 1, size: int = 10):
    offset = (page - 1) * size
    stmt = (
        select(AiMessage)
        .order_by(AiMessage.id.desc())   # 分页必须有稳定排序
        .limit(size)
        .offset(offset)
    )
    return session.execute(stmt).scalars().all()

with Session(engine) as session:
    print(page_query(session, page=2, size=10))   # 第 2 页，每页 10 条
```

### 模板5：异步引擎 + 会话工厂 + FastAPI 接口

```python
# 依赖：uv add aiomysql cryptography
from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

app = FastAPI()

engine = create_async_engine(
    "mysql+aiomysql://root:1234@localhost:3306/ai_partner_db?charset=utf8mb4",
    echo=True,
)
session_factory = async_sessionmaker(engine)

@app.get("/api/messages")
async def list_messages():
    session: AsyncSession = session_factory()
    try:
        result = await session.execute(select(AiMessage).order_by(AiMessage.id.desc()).limit(20))
        return {"code": 200, "data": [m.content for m in result.scalars().all()]}
    finally:
        await session.close()
```

### 模板6：删除「会话 + 其全部消息」（主从表顺序不能反）

```python
from sqlalchemy import select, delete

async def remove_session(session, session_name: str):
    # 1. 先拿会话 id
    rs = await session.execute(select(AiSession.id).where(AiSession.session_name == session_name))
    session_id = rs.scalars().one()
    # 2. 先删子表（消息）
    await session.execute(delete(AiMessage).where(AiMessage.session_id == session_id))
    # 3. 再删主表（会话）
    await session.execute(delete(AiSession).where(AiSession.session_name == session_name))
    # 4. 一次提交
    await session.commit()
```

## 四、典型题与标准答案

### 题1（简答）
**问**：什么是 SQLAlchemy？什么是 ORM？
**答**：SQLAlchemy 是 Python 中功能强大的数据库工具库，同时是一个 ORM 框架。ORM 即 Object Relational Mapping（对象关系映射），它把数据库的表映射为类、字段映射为属性、行映射为对象，使开发者能用操作对象的方式完成增删改查，由框架自动生成并执行 SQL，大幅减少手写 SQL 的重复工作。

### 题2（简答）
**问**：写出 MySQL + pymysql 的数据库连接串格式，并逐段说明各部分含义。
**答**：格式为 `数据库类型+数据库驱动://用户名:密码@主机名:端口号/数据库名`。示例 `mysql+pymysql://root:1234@localhost:3306/db02`：`mysql+pymysql` 是数据库类型与驱动，`root` 是用户名，`1234` 是密码，`localhost` 是主机，`3306` 是端口，`db02` 是数据库名。需要指定字符集时追加 `?charset=utf8mb4`。

### 题3（简答）
**问**：为什么要使用数据库连接池？`pool_size`、`max_overflow`、`pool_recycle`、`pool_pre_ping` 分别是什么含义？
**答**：新建一次数据库连接需要 TCP 三次握手、身份认证、服务端分配内存与线程资源，开销较大；连接池提前创建一批连接并循环复用，把这些开销从每次请求降为一次，从而提升性能。`pool_size` 是核心连接数，常驻池中、用完归还（默认 5）；`max_overflow` 是溢出连接数，超出核心数时临时创建、用完即关（默认 10）；`pool_recycle` 是连接最大存活秒数，超时销毁重建，防止被 MySQL 主动断开（默认 -1 表示永久有效）；`pool_pre_ping=True` 表示每次取连接前先探活，失效则重连。

### 题4（简答）
**问**：声明 ORM 模型类时，`__tablename__`、`Mapped[...]`、`mapped_column()` 各起什么作用？
**答**：`__tablename__` 指定当前类映射的数据库表名；`Mapped[...]` 是类型注解，方括号内写该属性在 Python 中的类型（如 `int`、`str`、`datetime`）；`mapped_column()` 描述该字段在数据库中的信息，包括字段类型、是否主键、是否自增、是否允许为空、是否唯一、默认值与注释。

### 题5（代码）
**问**：用 SQLAlchemy 2.0 风格查询 `ai_message` 表中 `session_id=1` 且 `role='user'` 的全部记录，按 `create_time` 降序，只取前 10 条。
**答**：
```python
from sqlalchemy import select

stmt = (
    select(AiMessage)
    .where(AiMessage.session_id == 1, AiMessage.role == "user")
    .order_by(AiMessage.create_time.desc())
    .limit(10)
)
with Session(engine) as session:
    result = session.execute(stmt).scalars().all()
```
多个条件写在同一个 `where()` 中默认是 AND 关系。

### 题6（简答）
**问**：`one()`、`one_or_none()`、`all()`、`scalars()`、`mappings()` 有什么区别？
**答**：`one()` 要求结果有且仅有一条，返回单条，0 条或多条都抛异常；`one_or_none()` 在 0 条时返回 `None`，多条仍抛异常；`all()` 返回列表，0 条返回空列表；`scalars()` 把每行扁平化为第一个元素，查模型时得到对象列表、查单列时得到值列表；`mappings()` 把每行转成字典（RowMapping），可按列名取值，适合直接返回 JSON。

### 题7（简答）
**问**：修改数据有哪两种方式？各自的适用场景与性能差异是什么？
**答**：方式一是 `session.execute(update(Model).where(...).values(...))`，只访问一次数据库，适合按条件批量更新，性能更高；`values()` 既支持关键字传参也支持字典传参。方式二是先查出对象（如 `session.get(AiMessage, 1)`），再给属性重新赋值，`commit()` 时 ORM 自动生成 UPDATE，需要查询一次、更新一次共两次数据库交互，性能较低，适合单条记录更新且需要先做业务判断的场景。两者都必须 `commit()`。

### 题8（代码）
**问**：删除 `id` 为 7 或 11 的两条消息，写出代码。
**答**：
```python
from sqlalchemy import delete

with Session(engine) as session:
    session.execute(delete(AiMessage).where(AiMessage.id.in_([7, 11])))
    # 等价写法：delete(AiMessage).where(or_(AiMessage.id == 7, AiMessage.id == 11))
    session.commit()
```

### 题9（分析）
**问**：为什么异步代码中不能写 `await session.execute(stmt).scalars().all()`？
**答**：`await` 只作用于紧跟其后的第一个表达式，即只等待 `session.execute(stmt)`；该方法返回的是一个协程对象，协程对象没有 `scalars` 方法，因此链式调用会报错。正确写法是先 `result = await session.execute(stmt)` 拿到执行结果，再调用 `result.scalars().all()`。

### 题10（简答）
**问**：`Session(engine)` 与 `sessionmaker` / `async_sessionmaker` 有什么区别？项目中为什么推荐后者？
**答**：`Session(engine)` 是每次使用时直接实例化一个会话对象，适合入门程序与脚本；`sessionmaker` / `async_sessionmaker` 是会话工厂，先创建工厂再通过 `session_factory()` 生产 Session。工厂可以预配置参数、统一管理所有会话、避免每处重复传参，因此项目开发中推荐使用会话工厂。

### 题11（简答）
**问**：一次数据库连接的创建要经历哪三步？这解释了连接池存在的意义吗？
**答**：第一步，客户端基于 TCP 协议与 MySQL 服务端三次握手确认连接建立；第二步，发送认证请求进行身份校验，确认用户名和密码正确；第三步，服务端为该连接分配内存、线程等资源。三步都有网络与系统开销，因此需要连接池复用以避免频繁创建销毁。

### 题12（综合）
**问**：把「删除某个会话」的接口从文件存储改为数据库存储，需要注意什么？
**答**：该会话的数据分布在两张表：`ai_session`（会话本身）与 `ai_message`（该会话的全部消息）。由于消息表通过 `session_id` 关联会话，必须先按 `session_name` 查出会话 `id`，然后先删 `ai_message` 中该 `session_id` 的记录、再删 `ai_session` 中的会话记录，两次删除放在同一个事务中一次 `commit()` 提交，最后关闭会话。顺序不能反，否则会残留孤儿消息。

### 题13（简答）
**问**：`echo=True` 有什么作用？生产环境应如何设置？
**答**：`echo=True` 会把连接产生的 SQL 语句输出到日志中，便于调试与验证 ORM 生成的 SQL 是否符合预期；生产环境一般设为 `False`，避免大量 SQL 日志影响性能与日志可读性。

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 只 `add()` 不 `commit()`，以为已入库 | 增删改都必须 `commit()`，否则事务未提交，数据库无变化 |
| 忘记关闭 Session，连接不归还连接池 | 用 `with Session(engine) as session:`，或 `try/finally` 中 `close()` |
| 异步中 `await` 整条链式调用 | `result = await session.execute(stmt)`，再 `result.scalars().all()` |
| 条件里写 `AiMessage.id = 1` | 必须写 `==`，`==` 已被重载为生成 SQL 条件 |
| `one()` 用于可能 0 条或多条的结果 | 0 条可能 → `one_or_none()`；多条 → `all()` |
| 忘记 `from sqlalchemy import select, and_, or_, update, delete` | 这些都不是内置函数，必须显式导入 |
| 连接串漏写驱动，只写 `mysql://` | 写 `mysql+pymysql://`（同步）或 `mysql+aiomysql://`（异步） |
| `pool_recycle` 设得比 MySQL `wait_timeout` 还大 | `pool_recycle` 必须小于服务端超时，防止取到死连接 |
| 分页不排序，翻页出现重复/漏数据 | 分页必须配合 `order_by`，通常追加主键保证顺序稳定 |
| `select()` 只写字段却用 `scalars().one().role` 取属性 | 只查字段时结果是标量/元组，取对象要 `select(模型类)` |
| 批量删除先删主表再删子表 | 先删子表（消息），再删主表（会话） |
| 模型属性名与表字段名不一致 | 属性名必须与列名一致，否则映射不到该列 |
| 认为 `create_engine()` 会立刻建立连接 | 引擎是惰性的，首次执行语句时才从池中取连接 |
| 用 `session.query()` 旧写法混搭 `select()` | 原文统一使用 2.0 的 `select()` + `execute()` 风格，不要混用 |
| 以为原文讲了分组查询就有代码 | 原文仅在开头提到「分组查询」，未展开 `group_by` 用法（原文未展开） |

## 六、一句话记忆卡

- ORM 三映射：表↔类、字段↔属性、行↔对象。
- SQLAlchemy 定位：Python 数据库工具库 + ORM 框架，用对象代替手写 SQL。
- 连接串：`数据库+驱动://用户名:密码@主机:端口/库名`，MySQL 同步用 `mysql+pymysql`，异步用 `mysql+aiomysql`。
- 引擎：`create_engine()` 管连接与连接池；`echo=True` 打印 SQL。
- 连接池四参数：`pool_size` 正式工、`max_overflow` 临时工、`pool_recycle` 保质期、`pool_pre_ping` 用前探活。
- 建模三件套：`DeclarativeBase` 定基类、`__tablename__` 定表、`mapped_column` 定字段。
- 类型对照：`int→Integer`、`str→String(n)`、`datetime→DateTime`。
- Session 是事务边界：不 `commit` 不落库，用完必 `close`。
- 会话工厂：`sessionmaker` / `async_sessionmaker`，预配置、统一管理。
- 查询三步：`select()` 构建 → `execute()` 执行 → `scalars()/mappings()` 取值。
- 取值口诀：确定一条 `one`，可能没有 `one_or_none`，多条 `all`，要对象 `scalars`，要字典 `mappings`。
- 多条件：逗号即 AND，显式用 `and_` / `or_`。
- 分页：`limit(条数).offset((页-1)*每页)`，且必须 `order_by`。
- 改数据：批量用 `update().values()`，单条用「查出来改属性」。
- 删数据：`delete().where()`，批量用 `in_()`，主从表先删子表。
- 异步三换：`pymysql→aiomysql`、`create_engine→create_async_engine`、`sessionmaker→async_sessionmaker`，并给 IO 方法加 `await`。
- `await` 只等第一个表达式：先拿 `result`，再 `.scalars()`。
