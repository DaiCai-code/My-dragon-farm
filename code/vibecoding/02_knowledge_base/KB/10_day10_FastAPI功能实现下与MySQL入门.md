# day10 FastAPI 功能实现（下）与 MySQL 入门

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/HbuIw5tEVifKOUkC6OQcMEgwnPg
> 一句话主旨：补齐会话列表、加载指定会话、删除会话三个接口，并用 Restful 规范统一设计、用 logging 记录运行日志、用全局异常处理器兜底；随后从"文件存储的四大缺陷"过渡到 MySQL，掌握数据库基本概念、SQL 分类、DDL 库表操作与建表约束。

## 一、知识地图

- 1.1 会话列表：`GET /api/sessions`，读目录 → 过滤 `.json` → 去后缀 → 倒序
- 1.2 加载指定会话：`GET /api/sessions/{session_name}`，路径参数 + 读文件
- 1.3 删除会话：`DELETE /api/sessions/{session_name}`，`os.remove` 删文件
- 1.4 Restful 开发规范：用 URL 定位资源、用请求方法表达操作，资源名用复数
- 1.5 日志记录
  - 1.5.1 介绍：`logging` 模块、三步配置、五个级别
  - 1.5.2 记录项目日志：`basicConfig`、格式化占位符、关闭日志
- 1.6 异常处理
  - 1.6.1 自定义异常处理器：`@app.exception_handler(Exception)` + `JSONResponse`
  - 1.6.2 `Request` 对象：`method`、`url`、`headers`、`client`、`cookie`
- 1.7 文件存储的四大问题：并发冲突、统计性能低、维护困难、不安全
- 2.1 数据库概述：DB / DBMS / SQL 三者关系
- 2.2 安装：MySQL 社区版 8.0.34
- 2.3 数据模型
  - 2.3.1 数据模型：服务器 → 数据库 → 表 → 记录
  - 2.3.2 关系型数据库 RDBMS：基于二维表
- 2.4 SQL 语句：DDL / DML / DQL / DCL 四大类
- 2.5 DDL 数据库操作：`show databases`、`select database()`、`create database`、`use`、`drop database`
- 2.6 图形化工具：DataGrip 连接 MySQL（默认端口 3306）
- 2.7 表操作
  - 2.7.1 创建表：`create table` 语法与字段注释
  - 2.7.2 约束：主键、非空、唯一、默认、自增、外键

## 二、核心考点详解

### 考点1：会话列表接口（目录读取 + 去后缀 + 倒序）

**定义**：会话列表不需要读文件内容，只需把 `sessions` 目录下所有 `.json` 文件的文件名取出、去掉后缀作为会话名，再按名称倒序排列即可，因为会话名本身就是时间戳格式。

**要点**：
- `os.listdir(SESSION_DIR)` 返回目录下所有文件名（含后缀）。
- 用 `path.endswith(".json")` 过滤掉非 JSON 文件。
- `path[:-5]` 切掉末尾 5 个字符 `.json`，得到会话名。
- `result_paths.sort(reverse=True)` 倒序，保证最新会话排最前。
- 响应 `data` 是字符串列表，不是对象列表。

**示例**：
```python
@app.get("/api/sessions", summary="加载会话列表", response_model=ApiResponse,
         description="加载会话列表接口", tags=["会话管理"])
def load_sessions():
    list_paths = os.listdir(SESSION_DIR)
    result_paths = []
    for path in list_paths:
        if path.endswith(".json"):
            result_paths.append(path[:-5])
    result_paths.sort(reverse=True)
    return ApiResponse(code=200, message="加载会话列表成功", data=result_paths)
```

**输出/结论**：`["2026-05-25_10-47-15", "2026-04-27_14-45-33", "2026-04-27_14-22-06"]`，最新会话在最前。

### 考点2：路径参数接口（加载指定会话）

**定义**：URL 中 `{session_name}` 是路径参数占位符，FastAPI 会把 URL 中对应位置的值按函数同名参数的类型注解自动转换并传入。

**要点**：
- 装饰器写法：`@app.get("/api/sessions/{session_name}")`，花括号内是参数名。
- 函数签名写同名参数并标类型：`def load_session_by_name(session_name: str)`。
- 请求 `/api/sessions/2026-05-25_10-47-15` 时，`session_name` 即 `2026-05-25_10-47-15`。
- 路径参数与查询参数的区别：路径参数是 URL 的一部分（用 `/` 拼接），查询参数在 `?` 之后（用 `&` 连接）。
- 拿到参数后先拼文件路径，再判存在、读 JSON，最后原样响应整个会话对象。

**示例**：
```python
@app.get("/api/sessions/{session_name}", summary="加载指定会话", response_model=ApiResponse,
         description="加载指定会话接口", tags=["会话管理"])
def load_session_by_name(session_name: str):
    file_path = get_session_path(session_name)
    if not os.path.exists(file_path):
        return ApiResponse(code=500, message="会话不存在")
    with open(file_path, "r", encoding="utf-8") as f:
        load_data = json.load(f)
    return ApiResponse(code=200, message="加载指定会话成功", data=load_data)
```

**输出/结论**：返回该会话的 `nick_name`、`nature`、`session_name`、`messages` 四项完整数据。

### 考点3：DELETE 接口（删除会话）

**定义**：删除会话就是删除该会话对应的 JSON 文件，使用 `DELETE` 方法 + 路径参数，`os.remove()` 执行物理删除。

**要点**：
- 装饰器：`@app.delete("/api/sessions/{session_name}", ...)`。
- 删除前必须判存在，否则 `os.remove` 会抛 `FileNotFoundError`。
- 删除成功后 `data` 返回 `None`（因为无数据可返回）。
- 前后端约定：`DELETE` 删除、`GET` 查询、`POST` 新增、`PUT` 修改。

**示例**：
```python
@app.delete("/api/sessions/{session_name}", summary="删除会话", response_model=ApiResponse,
            description="删除会话接口", tags=["会话管理"])
def delete_session(session_name: str):
    file_path = get_session_path(session_name)
    if not os.path.exists(file_path):
        return ApiResponse(code=500, message="会话不存在")
    os.remove(file_path)
    return ApiResponse(code=200, message="删除会话成功")
```

**输出/结论**：`{"code": 200, "message": "删除会话成功", "data": null}`，磁盘上对应文件消失。

### 考点4：Restful 开发规范

**定义**：Restful 指遵循 REST（REpresentational State Transfer，表述性状态转换）架构风格的 API 设计方式，它用 URL 定位"资源"，用 HTTP 请求方法表达"对资源做什么操作"。

**要点**：
- 四种方法与四种操作的对应关系：`GET` 查询、`POST` 新增、`PUT` 修改、`DELETE` 删除。
- 同一资源用同一 URL，靠方法区分行为，例如：
  - `GET /api/users/1`：查询 id 为 1 的用户
  - `POST /api/users`：新增用户
  - `PUT /api/users`：修改用户
  - `DELETE /api/users/1`：删除 id 为 1 的用户
- 资源名用**复数**（加 s），表示"这一类资源"，如 `users`、`emps`、`books`。
- REST 是**风格/约定**，不是强制规定，必要时可以打破。
- 好处：URL 更简洁、更规范、更优雅，一眼能看出操作意图。

**示例**：
```
GET    /api/users/1     查询
POST   /api/users       新增
PUT    /api/users       修改
DELETE /api/users/1     删除
```

**输出/结论**：URL 只描述"对哪个资源"，方法描述"做什么动作"，两者组合即可表达全部增删改查。

### 考点5：logging 日志模块（三步配置）

**定义**：日志是程序运行时主动打印/记录下来的文字信息，用于监控程序执行状态；Python 官方用 `logging` 模块替代 `print`，因为 `print` 没有时间、不好控制开关、也无法显示打印所在的行号。

**要点**：
- 三步走：导入模块 → `basicConfig` 配置 → 调用 `logging.info(...)` / `logging.error(...)` 记录。
- `level`：日志级别门槛，只有**当前级别及以上**的日志才会输出。
- 五个级别由低到高：`DEBUG` < `INFO` < `WARNING` < `ERROR` < `FATAL`（`CRITICAL` 同级）。
- 常规运行信息用 `INFO`；错误、异常用 `ERROR`；想彻底关闭日志把级别设为 `FATAL`。
- `format` 常用占位符：`%(asctime)s` 时间、`%(levelname)s` 级别名、`%(filename)s` 文件名、`%(lineno)d` 行号、`%(message)s` 日志内容。

**示例**：
```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s"
)

logging.info("获取预设列表")
logging.error("后端代码异常")
```

**输出/结论**：形如 `2026-05-25 10:47:15,123 - INFO - [main.py:42] - 获取预设列表`，时间、级别、位置、内容一目了然。

### 考点6：项目日志改造与关闭日志

**定义**：把项目中所有 `print(...)` 换成 `logging.info(...)`，即可获得带时间戳、带行号、可统一开关的日志输出。

**要点**：
- 改造方式：删除或注释 `print`，同位置改为 `logging.info(f"...")`，需要记录异常时用 `logging.error`。
- 关闭业务日志：把 `basicConfig` 的 `level` 改为 `logging.FATAL`，低于 FATAL 的日志全部不输出。
- 关闭 uvicorn 自带的访问日志：`uvicorn.run(app, host="0.0.0.0", port=8000, access_log=False)`。
- 两者相互独立：`basicConfig` 管自己代码打的日志，`access_log` 管框架打印的每次请求记录。

**示例**：
```python
logging.basicConfig(
    level=logging.FATAL,
    format="%(asctime)s - %(levelname)s - [%(filename)s : %(lineno)d] - %(message)s"
)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, access_log=False)
```

**输出/结论**：控制台不再刷出任何 INFO 日志和请求访问记录，只剩真正的严重错误。

### 考点7：全局异常处理器（@app.exception_handler）

**定义**：用 `@app.exception_handler(Exception)` 注册一个全局异常处理函数，任何视图函数中未捕获的异常都会被它接住，统一返回标准错误响应，避免把堆栈暴露给前端。

**要点**：
- 两种方案对比：逐个接口写 `try...except`（繁琐、不推荐）；全局异常处理器（一次注册、一劳永逸、推荐）。
- 四步写法：① 用 `@app.exception_handler(Exception)` 装饰；② 定义 `def 函数名(request: Request, e: Exception)`；③ 在函数内用 `logging.error` 记录异常原因、请求方式、请求路径、请求头；④ 返回 `JSONResponse`。
- 必须从 `fastapi` 导入 `Request`，从 `fastapi.responses` 导入 `JSONResponse`。
- 统一响应体：`{"code": 500, "message": "后端代码异常，请联系开发人员即时排查", "data": None}`。
- `Exception` 是绝大多数异常的父类，注册它即可兜住常规运行时错误。

**示例**：
```python
import logging
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
def exception_handle(request: Request, e: Exception):
    logging.error(f"异常的原因为：{e}")
    logging.error(f"请求方式：{request.method}")
    logging.error(f"请求路径：{request.url}")
    logging.error(f"请求头信息：{request.headers}")
    return JSONResponse(
        content={"code": 500, "message": "后端代码异常，请联系开发人员即时排查", "data": None}
    )
```

**输出/结论**：接口内部报错时，前端收到的是结构统一的 JSON，而不是 500 堆栈页面，同时服务端日志留下了完整排查线索。

### 考点8：Request 对象

**定义**：异常处理函数的 `request` 参数是 FastAPI（Starlette）中 `Request` 类的实例，代表客户端发来的这一次 HTTP 请求，所有请求相关的信息都能从它身上取到。

**要点**：
- `request.url`：完整的请求 URL。
- `request.method`：HTTP 方法（`GET`、`POST` 等）。
- `request.headers`：请求头信息（如 `User-Agent`、`Authorization` 令牌）。
- `request.client`：客户端 IP 与端口（`host`、`port`）。
- `request.cookie`：Cookie 信息。
- 用途：记录日志、做鉴权、定位问题来源。

**示例**：
```python
logging.error(f"请求方式：{request.method}")
logging.error(f"请求路径：{request.url}")
logging.error(f"请求头信息：{request.headers}")
```

**输出/结论**：日志中可还原"谁、用什么方法、访问了哪个地址、带了什么头"，便于复现问题。

### 考点9：文件存储的四大局限（为什么要用数据库）

**定义**：用普通 JSON 文件当"数据库"，在单机小数据量下可行，但在真实项目中存在四类无法回避的问题，这正是引入 MySQL 的原因。

**要点**：
- 并发冲突：项目可能被多人同时访问，多人同时读写同一份文件会互相覆盖、数据错乱。
- 查询统计性能低下：要统计、查询、分析数据，必须读出所有文件再逐个解析，效率极低。
- 数据维护困难：增、删、改都要手工读写整个文件，操作繁琐、易出错。
- 数据不安全：普通文件的读写权限限制弱，缺乏权限控制与事务保护。
- 结论：需要专门的数据库管理系统来统一存储、查询、并发控制与权限管理。

**示例**：
```
文件方案：sessions/2026-05-25_10-47-15.json  → 每个会话一个文件
问题：多人同时写同一文件 → 后者覆盖前者；统计"总消息数"→ 要读所有文件
```

**输出/结论**：文件适合做配置和演示数据，业务数据应交由数据库管理。

### 考点10：数据库三大基本概念（DB / DBMS / SQL）

**定义**：数据库（DataBase，DB）是存储和管理数据的仓库；数据库管理系统（DataBase Management System，DBMS）是操作和管理数据库的大型软件；SQL（Structured Query Language，结构化查询语言）是操作关系型数据库的编程语言，定义了统一标准。

**要点**：
- 三者关系：程序员 → 向 DBMS 发送 SQL → DBMS 操作 DB 中的数据。
- 学习数据库开发，最重要的就是学 SQL 语句。
- 常见数据库：Oracle（大型收费）、MySQL（开源免费，Sun → Oracle，分社区版/旗舰版）、SQL Server（微软，C#/.NET 常用）、PostgreSQL（开源，占有率上升）、DB2（IBM 大型收费）、SQLite（嵌入式微型，Android 内置）、MariaDB（MySQL 分支，兼容性好）。
- 课程使用 MySQL 社区版 8.0.34（免费、无官方技术支持；商业版收费、提供 30 天试用与技术支持）。

**示例**：
```
程序员 --SQL语句--> DBMS(MySQL) --操作--> 数据库(DB) --包含--> 表 --包含--> 记录
```

**输出/结论**：DB 是仓库，DBMS 是管理员，SQL 是与管理员沟通的语言。

### 考点11：数据模型与关系型数据库（RDBMS）

**定义**：关系型数据库是建立在关系模型基础上、由多张相互连接的**二维表**组成的数据库；二维表即由行和列组成的表。

**要点**：
- 层级关系：一个数据库服务器可创建多个数据库 → 一个数据库可包含多张表 → 一张表可包含多行记录。
- 存数据三步：先建数据库 → 再建数据表 → 最后往表里存数据。
- 二维表优点：格式统一、便于维护；用 SQL 操作、标准统一、支持复杂查询。
- MySQL、Oracle、DB2、SQL Server 都是关系型数据库。
- 判别标准：基于二维表存储的是关系型数据库，否则是非关系型数据库。

**示例**：
```
MySQL 服务器
 └── 数据库 itcast
      └── 表 tb_user
           ├── 字段：id、username、name、age、gender
           └── 记录：1, 'zhangsan', '张三', 23, '男'
```

**输出/结论**："服务器—库—表—记录"四层结构，是 MySQL 组织数据的固定骨架。

### 考点12：SQL 的四大分类

**定义**：SQL 按功能分为 DDL、DML、DQL、DCL 四类，分别负责"定义结构、操作数据、查询数据、控制权限"。

**要点**：
- DDL（Data Definition Language，数据定义语言）：定义数据库对象（数据库、表），如 `create`、`alter`、`drop`。
- DML（Data Manipulation Language，数据操作语言）：对表中的**数据**做增、删、改，如 `insert`、`update`、`delete`。
- DQL（Data Query Language，数据查询语言）：查询表中记录，关键字 `select`。
- DCL（Data Control Language，数据控制语言）：定义访问权限与安全级别。
- 记忆：DDL 动"结构"，DML 动"数据"，DQL 只"看数据"，DCL 管"权限"。

**示例**：
```
DDL: create database / create table / alter table / drop table
DML: insert into / update / delete from
DQL: select
DCL: 权限控制
```

**输出/结论**：见到语句先归类，就能判断它改的是结构、数据还是权限。

### 考点13：DDL 数据库操作（查、建、用、删）

**定义**：DDL 中针对数据库的四个基本操作：查询数据库、创建数据库、使用数据库、删除数据库。

**要点**：
- 查询所有数据库：`SHOW DATABASES;`
- 查询当前数据库：`SELECT DATABASE();`
- 创建数据库：`CREATE DATABASE [IF NOT EXISTS] 数据库名 [DEFAULT CHARSET utf8mb4];`
- 使用/切换数据库：`USE 数据库名;`（操作某库前必须先切换进去）
- 删除数据库：`DROP DATABASE [IF EXISTS] 数据库名;`
- 同名数据库不能重复创建，否则报错，用 `IF NOT EXISTS` 规避；删除不存在的库会报错，用 `IF EXISTS` 规避。
- MySQL 8 之后默认字符集就是 `utf8mb4`，可以不指定。
- 语法中的 `DATABASE` 可替换为 `SCHEMA`，如 `CREATE SCHEMA db01;`、`SHOW SCHEMAS;`。

**示例**：
```sql
SHOW DATABASES;
SELECT DATABASE();
CREATE DATABASE IF NOT EXISTS itcast DEFAULT CHARSET utf8mb4;
USE itcast;
DROP DATABASE IF EXISTS itcast;
```

**输出/结论**：建库用 `CREATE`、进库用 `USE`、看库用 `SHOW`、删库用 `DROP`，四个动词对应四种操作。

### 考点14：图形化工具 DataGrip 连接 MySQL

**定义**：开发中通常用图形化工具操作数据库以提高效率，DataGrip 是 JetBrains 出品、可管理 MySQL/Oracle/PostgreSQL 的数据库工具。

**要点**：
- 连接步骤：添加数据源 → 选择 MySQL → 下载驱动（需联网）→ 填 IP、端口（默认 3306）、用户名、密码 → 测试连接 → 确定。
- 连接成功后左侧树中可看到所有数据库。
- MySQL 安装后自带的系统数据库**不要删除**。
- 表结构的查看、修改、删除，工作中一般直接在图形化界面完成。

**示例**：
```
Host: localhost    Port: 3306
User: root         Password: ******
```

**输出/结论**：能用 SQL 写出来的操作，图形化工具都能点出来，但考试与排错仍以 SQL 为准。

### 考点15：建表语法

**定义**：`CREATE TABLE` 用于在已选中的数据库中创建表，逐个声明字段名、字段类型、可选约束与注释。

**要点**：
- 语法骨架：`CREATE TABLE 表名(字段1 类型 [约束] [COMMENT '注释'], ..., 字段n 类型 [约束] [COMMENT '注释']) [COMMENT '表注释'];`
- 方括号 `[]` 内为可选项；**最后一个字段后面不能有逗号**。
- 每个字段建议写 `COMMENT`，方便后续维护与文档生成。
- 字段类型要与数据匹配：整数用 `int`，短字符串用 `varchar(n)`，单个字符用 `char(1)`。
- 建表前需先 `USE` 到目标数据库，否则表会建到当前库。

**示例**：
```sql
CREATE TABLE tb_user (
    id       INT          COMMENT 'ID,唯一标识',
    username VARCHAR(20)  COMMENT '用户名',
    name     VARCHAR(10)  COMMENT '姓名',
    age      INT          COMMENT '年龄',
    gender   VARCHAR(1)   COMMENT '性别'
) COMMENT '用户表';
```

**输出/结论**：表建好后只有结构没有数据，双击表可见字段列表，数据为空。

### 考点16：六类常见约束

**定义**：约束是建表时加在字段上的限制规则，用于保证数据的完整性、唯一性与合法性，由数据库自动校验。

**要点**：
- 主键 `PRIMARY KEY`：唯一标识一行记录，**非空且唯一**，一张表只能有一个主键。
- 非空 `NOT NULL`：该字段必须有值，不能为 `NULL`。
- 唯一 `UNIQUE`：该字段的值在整张表中不允许重复。
- 默认 `DEFAULT 值`：插入时未给该字段赋值，则自动使用默认值。
- 自增 `AUTO_INCREMENT`：整数主键自动递增（1、2、3…），通常与主键配合使用，插入时可传 `NULL` 让数据库自动生成。
- 外键 `FOREIGN KEY (字段) REFERENCES 主表(主键)`：保证本表字段的值必须存在于主表的主键中，用于维护表与表之间的关联关系。
- 无符号 `UNSIGNED`：数值类型专用，限定只能存正数（属于类型修饰，常与约束一起出现在字段定义中）。

**示例**：
```sql
CREATE TABLE employee (
    id          INT UNSIGNED PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    name        VARCHAR(10)  NOT NULL                 COMMENT '姓名',
    phone       CHAR(11)     UNIQUE                   COMMENT '手机号',
    gender      TINYINT UNSIGNED NOT NULL DEFAULT 1    COMMENT '性别,1:男,2:女',
    dept_id     INT          COMMENT '部门ID',
    CONSTRAINT fk_emp_dept FOREIGN KEY (dept_id) REFERENCES dept(id)
) COMMENT '员工信息表';
```

**输出/结论**：插入重复手机号或 `name` 为空都会被数据库拒绝；`id` 不传时自动从 1 递增。

## 三、代码模板库

### 模板1：会话列表 / 指定会话 / 删除会话（三接口合集）

```python
import os
import json

SESSION_DIR = "sessions"

def get_session_path(session_name: str) -> str:
    return f"{SESSION_DIR}/{session_name}.json"

# 1. 会话列表（倒序）
@app.get("/api/sessions", summary="获取会话列表", response_model=ApiResponse)
def get_sessions():
    session_list = []
    for name in os.listdir(SESSION_DIR):
        if name.endswith(".json"):
            session_list.append(name[:-5])
    session_list.sort(reverse=True)
    return ApiResponse(code=200, message="获取会话列表成功", data=session_list)

# 2. 加载指定会话（路径参数）
@app.get("/api/sessions/{session_name}", summary="加载指定会话", response_model=ApiResponse)
def get_session(session_name: str):
    path = get_session_path(session_name)
    if not os.path.exists(path):
        return ApiResponse(code=500, message="会话不存在")
    with open(path, "r", encoding="utf-8") as f:
        return ApiResponse(code=200, message="加载指定会话成功", data=json.load(f))

# 3. 删除会话
@app.delete("/api/sessions/{session_name}", summary="删除会话", response_model=ApiResponse)
def delete_session(session_name: str):
    path = get_session_path(session_name)
    if not os.path.exists(path):
        return ApiResponse(code=500, message="会话不存在")
    os.remove(path)
    return ApiResponse(code=200, message="删除会话成功")
```

### 模板2：logging 标准配置

```python
import logging

logging.basicConfig(
    level=logging.INFO,   # 只输出 INFO 及以上级别
    format="%(asctime)s - %(levelname)s - [%(filename)s : %(lineno)d] - %(message)s"
)

logging.info("获取会话列表")
logging.error(f"异常原因：{e}")
```

### 模板3：全局异常处理器

```python
import logging
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
def exception_handle(request: Request, e: Exception):
    logging.error(f"异常的原因为：{e}")
    logging.error(f"请求方式：{request.method}")
    logging.error(f"请求路径：{request.url}")
    logging.error(f"请求头信息：{request.headers}")
    return JSONResponse(
        content={"code": 500, "message": "后端代码异常，请联系开发人员即时排查", "data": None}
    )
```

### 模板4：DDL 建库建表全套

```sql
-- 查看所有数据库 / 当前数据库
SHOW DATABASES;
SELECT DATABASE();

-- 创建并使用数据库（MySQL 8 默认 utf8mb4）
CREATE DATABASE IF NOT EXISTS itcast DEFAULT CHARSET utf8mb4;
USE itcast;

-- 建表
CREATE TABLE tb_user (
    id       INT          PRIMARY KEY AUTO_INCREMENT COMMENT 'ID,唯一标识',
    username VARCHAR(20)  NOT NULL COMMENT '用户名',
    name     VARCHAR(10)  COMMENT '姓名',
    age      INT UNSIGNED COMMENT '年龄',
    gender   CHAR(1)      COMMENT '性别'
) COMMENT '用户表';

-- 删除库
DROP DATABASE IF EXISTS itcast;
```

## 四、典型题与标准答案

### 题1（简答）
**问**：加载会话列表时，为什么要 `path[:-5]`，而不是 `path.replace(".json", "")`？

**答**：`.json` 恰好是 5 个字符（点 + j + s + o + n），切片 `[:-5]` 直接去掉末尾 5 位，效率高且只影响结尾。`replace` 会替换字符串中所有出现的 `.json`，如果会话名中间恰好含该片段就会被误改。两者在本场景结果相同，但切片语义更精确。

### 题2（简答）
**问**：路径参数和查询参数有什么区别？请各举一例。

**答**：路径参数是 URL 路径的一部分，用花括号占位，如 `/api/sessions/{session_name}`，用于定位具体资源；查询参数位于 `?` 之后、多个用 `&` 连接，如 `/api/users?page=1&size=10`，通常用于过滤、分页等可选条件。路径参数在 FastAPI 中靠函数同名参数接收，查询参数靠普通函数参数接收。

### 题3（简答）
**问**：REST 风格中四种请求方法分别对应什么操作？为什么资源名建议用复数？

**答**：`GET` 查询、`POST` 新增、`PUT` 修改、`DELETE` 删除。资源名用复数（如 `users`、`books`）表示"这一类资源的集合"，而不是某一个具体资源；具体某一条则通过路径参数指定，如 `/users/1`。这样 URL 语义统一、规范、易读。REST 是约定而非强制规定，必要时可打破。

### 题4（简答）
**问**：为什么要用 `logging` 替代 `print`？

**答**：`print` 有三个缺陷：不输出时间、无法统一控制开关、不显示打印位置（文件与行号）。`logging` 可以通过 `basicConfig` 统一配置级别与格式，输出时间、级别、文件名、行号，还能通过调整级别一键开关日志，更适合生产环境排查问题。

### 题5（简答）
**问**：日志级别有哪些？如何只保留错误日志？如何彻底关闭日志？

**答**：由低到高为 `DEBUG`、`INFO`、`WARNING`、`ERROR`、`FATAL`。日志级别是门槛，只输出当前级别及以上的日志。只保留错误日志把 `level` 设为 `logging.ERROR`；彻底关闭设为 `logging.FATAL`。另外 uvicorn 自带的访问日志需单独关闭：`uvicorn.run(..., access_log=False)`。

### 题6（简答）
**问**：全局异常处理器的四个编写步骤是什么？为什么它优于在每个接口写 try...except？

**答**：① 用 `@app.exception_handler(Exception)` 装饰函数；② 定义 `def 函数名(request: Request, e: Exception)`；③ 在函数内记录异常信息（异常原因、请求方式、路径、请求头）；④ 返回 `JSONResponse` 统一错误结构。它只需注册一次即可覆盖所有接口，而逐个接口写 `try...except` 重复代码多、容易漏写，维护成本高。

### 题7（简答）
**问**：`request` 对象能获取哪些信息？

**答**：`request.url` 完整请求地址、`request.method` 请求方法、`request.headers` 请求头（含 `User-Agent`、`Authorization` 等）、`request.client` 客户端 IP 与端口、`request.cookie` Cookie 信息。它是 `Request` 类的实例，代表本次 HTTP 请求。

### 题8（简答）
**问**：用文件保存会话数据有哪些问题？为什么最终要换数据库？

**答**：四个问题：① 并发冲突，多人同时读写同一文件会互相覆盖；② 查询统计性能低，统计要遍历所有文件；③ 数据维护困难，增删改都要整文件读写；④ 数据不安全，文件权限控制弱。数据库（DBMS）提供并发控制、索引查询、事务与权限管理，能系统性解决这些问题。

### 题9（简答）
**问**：数据库、数据库管理系统、SQL 三者是什么关系？

**答**：数据库（DB）是存储和管理数据的仓库；数据库管理系统（DBMS）是操作和管理数据库的大型软件（如 MySQL）；SQL 是操作关系型数据库的编程语言，是统一标准。程序员把 SQL 发给 DBMS，由 DBMS 去操作数据库中的数据。

### 题10（简答）
**问**：什么是关系型数据库？判断标准是什么？举例说明。

**答**：关系型数据库（RDBMS）是建立在关系模型基础上、由多张相互连接的二维表组成的数据库，二维表即行列结构的表。判断标准是"是否基于二维表存储数据"，是则为关系型，否则为非关系型。MySQL、Oracle、DB2、SQL Server 都是关系型数据库；Redis 这类键值存储则不是。

### 题11（SQL）
**问**：写出创建 `itcast` 数据库（不存在才创建、字符集 utf8mb4）、切换进去、最后删除的 SQL。

**答**：
```sql
CREATE DATABASE IF NOT EXISTS itcast DEFAULT CHARSET utf8mb4;
USE itcast;
DROP DATABASE IF EXISTS itcast;
```

### 题12（SQL）
**问**：创建 `tb_user` 表，字段为：`id`（整型主键、自增）、`username`（变长 20、非空）、`name`（变长 10）、`age`（无符号整型）、`gender`（定长 1），并加字段注释与表注释。

**答**：
```sql
CREATE TABLE tb_user (
    id       INT UNSIGNED PRIMARY KEY AUTO_INCREMENT COMMENT 'ID,唯一标识',
    username VARCHAR(20) NOT NULL COMMENT '用户名',
    name     VARCHAR(10) COMMENT '姓名',
    age      INT UNSIGNED COMMENT '年龄',
    gender   CHAR(1) COMMENT '性别'
) COMMENT '用户表';
```

### 题13（简答）
**问**：SQL 分哪四大类？各举一个关键字。

**答**：DDL 数据定义语言（`CREATE` / `ALTER` / `DROP`，定义库表结构）；DML 数据操作语言（`INSERT` / `UPDATE` / `DELETE`，操作表中数据）；DQL 数据查询语言（`SELECT`，查询记录）；DCL 数据控制语言（定义访问权限与安全级别）。

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 会话名去后缀写成 `path[:-4]` | `.json` 是 5 个字符，用 `path[:-5]` |
| 忘记 `sort(reverse=True)`，最新会话排最后 | 会话名是时间戳，必须倒序 |
| 删除文件前不判断存在，直接 `os.remove` | 先 `os.path.exists`，不存在返回"会话不存在" |
| 路径参数名与函数参数名不一致 | 花括号内名字必须与函数参数名一致 |
| 把 REST 当强制规范，纠结必须怎么写 | REST 是风格约定，可打破；资源名习惯用复数 |
| 日志 `level` 配成 `DEBUG` 后抱怨输出太多 | 级别是门槛，生产用 `INFO` 或 `ERROR` |
| 只设 `level=FATAL` 却仍有请求日志 | 请求日志由 `uvicorn.run(..., access_log=False)` 控制 |
| 异常处理器只记录 `e`，不记录请求信息 | 同时记录 `method`、`url`、`headers`，便于定位 |
| 异常处理器返回 `dict` 而非 `JSONResponse` | 统一用 `JSONResponse(content={...})` 返回 |
| 建表语句最后一个字段后加了逗号 | 最后一个字段后不能有逗号 |
| 建表前没有 `USE 数据库名` | 先切换数据库，否则表建到错误的库 |
| 用 `CREATE DATABASE` 重复建同名库 | 加 `IF NOT EXISTS` |
| 把 `DROP DATABASE` 当清空表用 | 删库是不可逆操作，需谨慎并加 `IF EXISTS` |
| 认为 `code=500` 是 HTTP 状态码 | 它是响应体中的业务码 |

## 六、一句话记忆卡

- 会话列表：`os.listdir` → `endswith(".json")` → `[:-5]` → `sort(reverse=True)`。
- 路径参数：`/api/sessions/{session_name}` 对应 `def f(session_name: str)`。
- 删除会话：判断存在 + `os.remove`，方法用 `DELETE`。
- Restful：GET 查、POST 增、PUT 改、DELETE 删，资源名用复数。
- 日志三步：`import logging` → `basicConfig(level, format)` → `logging.info()`。
- 级别从低到高：DEBUG、INFO、WARNING、ERROR、FATAL；关日志设 `FATAL`。
- 异常兜底：`@app.exception_handler(Exception)` + `Request` + `JSONResponse`。
- 文件的四大坑：并发冲突、统计慢、维护难、不安全。
- 数据库三件套：DB 是仓库、DBMS 是软件、SQL 是语言。
- 数据层级：服务器 → 数据库 → 表 → 记录。
- SQL 四类：DDL 结构、DML 数据、DQL 查询、DCL 权限。
- 建库四动词：`SHOW` 看、`CREATE` 建、`USE` 进、`DROP` 删。
- 建表：`CREATE TABLE 表名(字段 类型 [约束] [COMMENT '注释'], ...) COMMENT '表注释';`
- 约束六件套：主键、非空、唯一、默认、自增、外键。
