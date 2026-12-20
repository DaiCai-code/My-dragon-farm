# day11 MySQL 与 SQL 语句

> 讲义原文：https://wcn4b8bw7lqr.feishu.cn/wiki/ChDDwRvy1imNixkY8sicRn2xnKb
> 一句话主旨：掌握 MySQL 的数据类型与表结构维护（DDL）、记录的增删改（DML）、单表查询的六大子句（DQL），以及用事务把多条操作捆成"要么全成功、要么全失败"的一个整体（ACID）。

## 一、知识地图

- 1.1 数据类型
  - 1.1.1 数值类型：`tinyint`、`int`、`decimal(总位数, 小数位数)`，`signed` 有符号 / `unsigned` 无符号
  - 1.1.2 字符串类型：`varchar`（变长）、`char`（定长）、`text`（长文本，不指定长度）
  - 1.1.3 日期时间类型：`date`（年月日）、`datetime`（年月日时分秒）
- 1.2 表操作
  - 1.2.1 查询表：`SHOW TABLES;`、`DESC 表名;`、`SHOW CREATE TABLE 表名;`
  - 1.2.2 修改表：`ALTER TABLE ... ADD / MODIFY / CHANGE / DROP`、`RENAME TABLE ... TO ...`
  - 1.2.3 删除表：`DROP TABLE [IF EXISTS] 表名;`
- 2.1 DML 增加：`INSERT INTO ... VALUES ...`（指定字段 / 全部字段 / 批量）
- 2.2 DML 修改：`UPDATE 表名 SET 字段 = 值 [WHERE 条件];`
- 2.3 DML 删除：`DELETE FROM 表名 [WHERE 条件];`
- 3.1 DQL 介绍：查询关键字 `SELECT`
- 3.2 DQL 六大子句
  - 3.2.1 基本查询：字段列表、`*`、`AS` 别名、`DISTINCT` 去重
  - 3.2.2 条件查询：比较运算符、逻辑运算符、`BETWEEN...AND`、`IN`、`LIKE`、`IS NULL`
  - 3.2.3 聚合函数：`COUNT`、`SUM`、`MAX`、`MIN`、`AVG`（忽略 NULL）
  - 3.2.4 分组查询：`GROUP BY` + `HAVING`，与 `WHERE` 的区别
  - 3.2.5 排序查询：`ORDER BY ... ASC / DESC`，多字段排序
  - 3.2.6 分页查询：`LIMIT 起始索引, 查询记录数`
- 4.1 事务操作：`START TRANSACTION` / `BEGIN` → 业务 SQL → `COMMIT` / `ROLLBACK`
- 4.2 事务四大特性：原子性、一致性、隔离性、持久性（ACID）
- 5.1 案例优化：`ai_preset`、`ai_session`、`ai_message` 三张表

## 二、核心考点详解

### 考点1：数值类型与 signed / unsigned

**定义**：MySQL 常用数值类型有 `tinyint`、`int`、`decimal`。`signed` 表示有符号（可正可负），`unsigned` 表示无符号（只能为正数）。

**要点**：
- `tinyint`：极小整数，适合年龄、性别、职位这类小范围取值。
- `int`：常规整数，适合 id、薪资等。
- `decimal(M, D)`：定点小数，`M` 是总位数，`D` 是小数位数；`decimal(4,1)` 表示总共 4 位、其中 1 位小数（最大 999.9）。
- 默认是 `signed`（有符号），需要只存正数时显式写 `unsigned`。
- 选型原则：不会出现负数且数值不大就用 `tinyint unsigned`；金额、分数等需要精确小数用 `decimal`，不要用浮点类型。

**示例**：
```sql
-- 年龄：不会出现负数，且数值不会太大
age TINYINT UNSIGNED,
-- 分数：总分 100 分，最多一位小数
score DECIMAL(4, 1),
-- 身高：总共 4 位，保留 2 位小数
height DECIMAL(4, 2)
```

**输出/结论**：`age` 存 -1 会报错；`score` 只能存形如 `98.5` 的值；`height` 可存 `175.50`。

### 考点2：字符串类型 varchar 与 char

**定义**：`varchar` 是变长字符串，定义的长度是**最大长度**，实际按数据长度分配空间；`char` 是定长字符串，不论实际多长，都按定义长度分配空间。

**要点**：
- `varchar(n)`：长度不固定时使用，如用户名、姓名、地址。
- `char(n)`：长度固定时使用，如身份证号、手机号、性别（`char(1)`）。
- `text`：长文本，不需要指定长度，如自我介绍、消息内容。
- 选择依据看"长度是否固定"，而不是看"长度大小"。
- 中文场景下 `varchar(10)` 表示最多 10 个字符。

**示例**：
```sql
-- 用户名：长度不定，最长不超过 50
username VARCHAR(50),
-- 手机号：固定 11 位
phone CHAR(11),
-- 自我介绍：长文本，不指定长度
self TEXT COMMENT '自我介绍',
-- 性别：固定 1 位
gender CHAR(1)
```

**输出/结论**：存 `'张三'` 时，`varchar(50)` 只占 2 个字符的空间，`char(11)` 仍占 11 位并用空格补齐。

### 考点3：日期时间类型 date 与 datetime

**定义**：`date` 只存年月日；`datetime` 存年月日时分秒。

**要点**：
- 只需要日期（生日、入职日期）用 `date`。
- 需要精确到时分秒（创建时间、更新时间）用 `datetime`。
- 插入时日期可以写成字符串，如 `'2023-01-01'`。
- 取当前系统时间用 MySQL 内置函数 `NOW()`。

**示例**：
```sql
birthday   DATE     COMMENT '出生日期',
create_time DATETIME COMMENT '创建时间'
```

**输出/结论**：`date` 显示 `2023-01-01`，`datetime` 显示 `2023-01-01 10:30:00`。

### 考点4：查看表结构的三条命令

**定义**：建表后需要确认结构，用 `SHOW TABLES`、`DESC`、`SHOW CREATE TABLE` 三条命令从"有哪些表""表有哪些字段""表是怎么建的"三个角度查看。

**要点**：
- `SHOW TABLES;`：列出当前数据库中的所有表。
- `DESC 表名;`：查看指定表的字段、字段类型、是否可为 NULL、是否存在默认值等信息。
- `SHOW CREATE TABLE 表名;`：查看该表的完整建表语句。
- 三者都要求先 `USE` 到目标数据库。
- 工作中查看、修改、删除表结构，多数直接在图形化界面完成。

**示例**：
```sql
SHOW TABLES;
DESC employee;
SHOW CREATE TABLE employee;
```

**输出/结论**：`DESC` 输出字段清单，`SHOW CREATE TABLE` 输出可直接复用的建表 SQL。

### 考点5：修改表结构（ALTER TABLE 四类操作）

**定义**：`ALTER TABLE` 用于在已有表上增删改字段，`RENAME TABLE` 用于改表名。

**要点**：
- 添加字段：`ALTER TABLE 表名 ADD 字段名 类型(长度) [COMMENT '注释'] [约束];`
- 修改字段类型：`ALTER TABLE 表名 MODIFY 字段名 新数据类型(长度);`（不改字段名）
- 修改字段名与类型：`ALTER TABLE 表名 CHANGE 旧字段名 新字段名 类型(长度) [COMMENT '注释'] [约束];`
- 删除字段：`ALTER TABLE 表名 DROP 字段名;`
- 修改表名：`RENAME TABLE 表名 TO 新表名;`
- 删除表：`DROP TABLE [IF EXISTS] 表名;`（表内全部数据一并删除）

**示例**：
```sql
ALTER TABLE employee ADD phone VARCHAR(11) COMMENT '手机号';
ALTER TABLE employee MODIFY phone CHAR(11) COMMENT '手机号';
ALTER TABLE employee CHANGE phone mobile CHAR(11) COMMENT '手机号';
ALTER TABLE employee DROP mobile;
RENAME TABLE employee TO emp;
DROP TABLE IF EXISTS employee;
```

**输出/结论**：`MODIFY` 只改类型，`CHANGE` 改名字顺带改类型，两者别混。

### 考点6：INSERT 增加数据（四种写法）

**定义**：`INSERT INTO` 向表中插入记录，支持指定字段插入、全部字段插入，以及一次插入多条。

**要点**：
- 指定字段插入：`INSERT INTO 表名 (字段1, 字段2) VALUES (值1, 值2);`
- 全部字段插入：`INSERT INTO 表名 VALUES (值1, 值2, ...);`（值的顺序必须与表字段顺序一致）
- 批量（指定字段）：`INSERT INTO 表名 (字段1, 字段2) VALUES (值1, 值2), (值1, 值2);`
- 批量（全部字段）：`INSERT INTO 表名 VALUES (...), (...);`
- 注意事项：类型必须匹配；日期可用字符串；不写字段名就要给每个字段传值；批量时每条记录一个括号、括号间用逗号。
- 自增主键插入 `NULL`，数据库会自动生成；`NOW()` 取当前时间。

**示例**：
```sql
-- 指定字段
INSERT INTO employee (name, gender, job, salary) VALUES ('张三', 1, 1, 5000);

-- 全部字段（id 自增传 NULL）
INSERT INTO employee VALUES (NULL, '花千骨', 1, 1, 5800, '2025-01-01', NOW(), NOW());

-- 批量插入
INSERT INTO employee (name, gender, job, salary) VALUES
    ('窦燕山', 1, 1, 5000),
    ('霍元甲', 1, 1, 5500),
    ('钟武迪', 1, 1, 6000);
```

**输出/结论**：批量语句只发一次请求就写入多行，比逐条 insert 效率高。

### 考点7：UPDATE 修改数据

**定义**：`UPDATE` 按条件修改表中已有记录的一个或多个字段值。

**要点**：
- 语法：`UPDATE 表名 SET 字段1 = 值1, 字段2 = 值2 [WHERE 条件];`
- `WHERE` 可有可无；**没有 WHERE 就会修改整张表的所有数据**，非常危险。
- 字段值可以基于原值计算，如 `salary = salary + 5000`。
- 修改数据时一般要同步更新 `update_time` 为当前时间。
- 多个赋值之间用逗号分隔。

**示例**：
```sql
-- 只改 id = 1 的员工
UPDATE employee SET name = '张三丰', gender = 1, update_time = NOW() WHERE id = 1;

-- 全表涨薪 500（无 where = 改全表）
UPDATE employee SET salary = salary + 500, update_time = NOW();
```

**输出/结论**：执行前先用同样的 `WHERE` 写一条 `SELECT` 确认范围，避免误改全表。

### 考点8：DELETE 删除数据

**定义**：`DELETE FROM` 按条件删除表中的记录，删除的是**行**，不是字段，也不是表结构。

**要点**：
- 语法：`DELETE FROM 表名 [WHERE 条件];`
- 无 `WHERE` 时删除整张表的所有数据（表结构仍在）。
- 不能删除某一个字段的值；要把某字段清空，应使用 `UPDATE 表名 SET 字段 = NULL WHERE ...`。
- 删除全部数据时若弹出确认提示，点击 Execute 即可。
- 记忆口诀：添加 `INSERT INTO`、修改 `UPDATE`、删除 `DELETE FROM`、条件 `WHERE`。

**示例**：
```sql
DELETE FROM employee WHERE id = 1;
DELETE FROM employee;              -- 清空整表数据，表结构保留
```

**输出/结论**：`DELETE FROM employee;` 后 `SELECT * FROM employee;` 返回空集，但 `DESC employee;` 仍能看到字段。

### 考点9：DQL 整体语法与执行顺序

**定义**：DQL 用 `SELECT` 查询表中记录，完整语法由 `SELECT`、`FROM`、`WHERE`、`GROUP BY`、`HAVING`、`ORDER BY`、`LIMIT` 七个部分组成，书写顺序固定。

**要点**：
- 书写顺序：`SELECT 字段列表 FROM 表名 WHERE 条件 GROUP BY 分组字段 HAVING 分组后条件 ORDER BY 排序字段 LIMIT 分页参数`。
- 学习拆分为：基本查询、条件查询、分组查询、排序查询、分页查询。
- 条件在分组前过滤，`HAVING` 在分组后过滤，排序在最后，分页在排序之后。
- 只查需要的字段，不要习惯性 `SELECT *`。

**示例**：
```sql
SELECT job, COUNT(*)
FROM employee
WHERE entry_date <= '2015-01-01'
GROUP BY job
HAVING COUNT(*) >= 2
ORDER BY COUNT(*) DESC
LIMIT 0, 5;
```

**输出/结论**：这条语句依次完成"筛人 → 按职位分组 → 过滤组 → 排序 → 取前 5 条"。

### 考点10：基本查询（字段、别名、去重）

**定义**：不带任何条件的最简查询，用于取字段、取全表、起别名、去重。

**要点**：
- 查询多个字段：`SELECT 字段1, 字段2 FROM 表名;`
- 查询所有字段：`SELECT * FROM 表名;`（`*` 不直观、影响效率，开发中尽量少用）
- 起别名：`SELECT 字段1 AS 别名1 FROM 表名;`，`AS` 可省略；别名含特殊字符（如空格）时用单引号或双引号包起来。
- 去重：`SELECT DISTINCT 字段列表 FROM 表名;`，`DISTINCT` 作用于其后所有字段的组合。

**示例**：
```sql
SELECT name, entry_date FROM employee;
SELECT name AS 姓名, entry_date AS '入职日期' FROM employee;
SELECT DISTINCT job FROM employee;
```

**输出/结论**：`DISTINCT job` 把重复职位合并，只返回每种职位一次。

### 考点11：条件查询（WHERE 与运算符）

**定义**：`WHERE` 后跟条件列表，用比较运算符和逻辑运算符组合出筛选条件，多个条件用 `AND` / `OR` 连接。

**要点**：
- 比较运算符：`>`、`>=`、`<`、`<=`、`=`、`!=`（或 `<>`）。
- 逻辑运算符：`AND`（并且）、`OR`（或者）、`NOT`（取反）。
- 区间：`BETWEEN 值1 AND 值2`，等价于 `>= 值1 AND <= 值2`，**两端都包含**。
- 枚举：`IN (值1, 值2, 值3)`，等价于多个 `OR`。
- 模糊查询 `LIKE`：`%` 匹配任意个字符，`_` 匹配单个字符。
  - `LIKE '李%'`：姓李；`LIKE '%小%'`：包含"小"；`LIKE '__'`：恰好两个字符。
- 空值判断：`IS NULL` / `IS NOT NULL`；**不能用 `= NULL` 或 `!= NULL`**。
- 字符串和日期要加引号。

**示例**：
```sql
-- 薪资不超过 5000
SELECT * FROM employee WHERE salary <= 5000;
-- 没有分配职位
SELECT * FROM employee WHERE job IS NULL;
-- 入职日期区间（含两端）
SELECT * FROM employee WHERE entry_date BETWEEN '2020-01-01' AND '2025-01-01';
-- 职位是 2、3、4
SELECT * FROM employee WHERE job IN (2, 3, 4);
-- 姓李 / 名字含"小" / 名字恰好两个字
SELECT * FROM employee WHERE name LIKE '李%';
SELECT * FROM employee WHERE name LIKE '%小%';
SELECT * FROM employee WHERE name LIKE '__';
```

**输出/结论**：`job IS NULL` 能查到未分配职位的记录，`job = NULL` 永远查不到任何行。

### 考点12：聚合函数（COUNT / SUM / MAX / MIN / AVG）

**定义**：聚合函数把一列多行数据"压缩"成一个统计值，常用于计数、求和、最值、平均。

**要点**：
- `COUNT(列)`：统计该列有多少行数据；`SUM` 求和；`MAX` 最大值；`MIN` 最小值；`AVG` 平均值。
- **聚合函数会忽略 NULL**，NULL 不参与统计：`COUNT(job)` 会少于总行数，`COUNT(id)` 才是总行数。
- `SUM` 作用于非数值类型时结果为 0。
- 统计总行数推荐 `COUNT(*)`：MySQL 底层做了优化；也可以 `COUNT(0)`、`COUNT('A')`（常量）。
- 聚合函数不能直接写在 `WHERE` 中，要过滤聚合结果必须用 `HAVING`。

**示例**：
```sql
SELECT COUNT(*) FROM employee;          -- 总人数
SELECT COUNT(job) FROM employee;        -- 有职位的行数（忽略 NULL）
SELECT AVG(salary) FROM employee;       -- 平均薪资
SELECT MAX(salary) FROM employee;       -- 最高薪资
SELECT MIN(salary) FROM employee;       -- 最低薪资
SELECT SUM(salary) FROM employee;       -- 薪资总额
```

**输出/结论**：`COUNT(id)` 得 30，`COUNT(job)` 得 29，差的那 1 行就是 `job` 为 NULL 的记录。

### 考点13：分组查询（GROUP BY 与 HAVING）

**定义**：分组就是按某一列（或多列）把相同值的数据归为一类，再对每一类做聚合计算；`GROUP BY` 负责分组，`HAVING` 负责对分组后的结果再过滤。

**要点**：
- 语法：`SELECT 字段列表 FROM 表名 [WHERE 条件] GROUP BY 分组字段名 [HAVING 分组后过滤条件];`
- 分组后查询的字段一般只能是**聚合函数**和**分组字段**，查其他字段没有意义。
- 执行顺序：`WHERE` → 聚合函数 → `HAVING`。
- `WHERE` 与 `HAVING` 的区别（面试题）：
  - 执行时机：`WHERE` 在分组**之前**过滤，不满足条件的行不参与分组；`HAVING` 在分组**之后**过滤结果组。
  - 判断对象：`WHERE` 不能判断聚合函数，`HAVING` 可以判断聚合函数。
- 常见组合：`SELECT 分组字段, COUNT(*) ... GROUP BY 分组字段`。

**示例**：
```sql
-- 按性别统计人数
SELECT gender, COUNT(*) FROM employee GROUP BY gender;

-- 2015 年前入职的人里，按职位分组，只保留人数 >= 2 的职位
SELECT job, COUNT(*)
FROM employee
WHERE entry_date <= '2015-01-01'
GROUP BY job
HAVING COUNT(*) >= 2;
```

**输出/结论**：第一条返回两行（男、女各一行）；第二条先筛人、再分组、再砍掉人数不足 2 的组。

### 考点14：排序查询（ORDER BY）

**定义**：`ORDER BY` 按一个或多个字段对结果排序，`ASC` 升序（默认）、`DESC` 降序。

**要点**：
- 语法：`SELECT 字段列表 FROM 表名 ORDER BY 字段1 排序方式1, 字段2 排序方式2 ...;`
- 升序是默认值，可以不写 `ASC`；降序必须写 `DESC`。
- 多字段排序：先按第一个字段排，第一个字段值相同时才按第二个字段排。
- `ORDER BY` 通常写在 `LIMIT` 之前。

**示例**：
```sql
-- 按入职时间升序（默认）
SELECT * FROM employee ORDER BY entry_date;
-- 按入职时间降序
SELECT * FROM employee ORDER BY entry_date DESC;
-- 入职时间升序，相同则按薪资降序
SELECT * FROM employee ORDER BY entry_date ASC, salary DESC;
```

**输出/结论**：多字段排序时，第二个字段只对"第一个字段相同的那些行"起作用。

### 考点15：分页查询（LIMIT）

**定义**：`LIMIT 起始索引, 查询记录数` 从指定位置开始取固定条数的记录，实现分页。

**要点**：
- 语法：`SELECT 字段列表 FROM 表名 LIMIT 起始索引, 查询记录数;`
- 起始索引从 **0** 开始。
- 计算公式：`起始索引 = (查询页码 - 1) × 每页显示记录数`。
- 查询第 1 页时起始索引可省略，简写为 `LIMIT 条数`。
- 分页是数据库方言，不同数据库实现不同，MySQL 用 `LIMIT`。
- 例：每页 5 条，第 1 页 `LIMIT 0, 5`（或 `LIMIT 5`），第 2 页 `LIMIT 5, 5`，第 3 页 `LIMIT 10, 5`。

**示例**：
```sql
SELECT * FROM employee LIMIT 0, 5;   -- 第 1 页
SELECT * FROM employee LIMIT 5;      -- 第 1 页的简写
SELECT * FROM employee LIMIT 5, 5;   -- 第 2 页
SELECT * FROM employee LIMIT 10, 5;  -- 第 3 页
```

**输出/结论**：页码 4、每页 10 条时，起始索引 = (4 - 1) × 10 = 30，即 `LIMIT 30, 10`。

### 考点16：事务与 ACID

**定义**：事务是一组操作的集合，是一个不可分割的工作单位，这组操作要么同时成功，要么同时失败。四大特性简称 ACID。

**要点**：
- MySQL 默认**自动提交**事务：每执行一条 DML 语句就立即隐式提交。
- 手动控制三步：`START TRANSACTION;`（或 `BEGIN;`）→ 执行业务 SQL → 全部成功则 `COMMIT;`，任一失败则 `ROLLBACK;`。
- 典型场景：银行转账、下单扣减库存、调薪并记日志。
- 原子性（Atomicity）：事务内的一组 SQL 是不可分割的工作单元，要么全部成功，要么全部失败。
- 一致性（Consistency）：事务完成后数据必须处于一致性状态，执行前后数据都必须满足业务约束。
- 隔离性（Isolation）：多个用户并发访问时，一个事务不能被其他事务干扰，一个事务的成功或失败对其他事务没有影响。
- 持久性（Durability）：事务一旦提交或回滚，对数据库的改变是永久的，即使数据库异常、重启，数据依然存在。

**示例**：
```sql
START TRANSACTION;

UPDATE employee SET salary = salary + 2000, update_time = NOW() WHERE id IN (5, 6);
INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (5, 'update', '涨薪2000元', NOW());
INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (6, 'update', '涨薪2000元', NOW());

COMMIT;      -- 全部成功，提交
-- ROLLBACK; -- 任意一步失败，回滚到事务开始前
```

**输出/结论**：若第二条日志插入失败，执行 `ROLLBACK` 后两笔调薪也一并撤销，不会出现"薪调了但没日志"的脏数据。

## 三、代码模板库

### 模板1：完整建表（含类型与约束）

```sql
CREATE TABLE employee (
    id          INT UNSIGNED PRIMARY KEY AUTO_INCREMENT COMMENT '主键',
    name        VARCHAR(10)  NOT NULL                 COMMENT '姓名',
    gender      TINYINT UNSIGNED NOT NULL             COMMENT '性别, 1:男, 2:女',
    job         TINYINT UNSIGNED                      COMMENT '职位, 1:班主任, 2:讲师, 3:学工主管, 4:教研主管, 5:咨询师',
    salary      INT UNSIGNED NOT NULL                 COMMENT '薪资',
    entry_date  DATE                                  COMMENT '入职日期',
    create_time DATETIME                              COMMENT '创建时间',
    update_time DATETIME                              COMMENT '更新时间'
) COMMENT '员工信息表';
```

### 模板2：DML 三件套

```sql
-- 新增（批量）
INSERT INTO employee (name, gender, job, salary, entry_date, create_time, update_time)
VALUES ('张三', 1, 1, 5000, '2023-01-01', NOW(), NOW()),
       ('李四', 2, 2, 6000, '2024-03-15', NOW(), NOW());

-- 修改
UPDATE employee SET salary = salary + 500, update_time = NOW() WHERE id = 1;

-- 删除
DELETE FROM employee WHERE id = 1;
```

### 模板3：单表查询六子句

```sql
SELECT job, COUNT(*) AS 人数, AVG(salary) AS 平均薪资
FROM employee
WHERE entry_date >= '2010-01-01'
GROUP BY job
HAVING COUNT(*) >= 2
ORDER BY 平均薪资 DESC
LIMIT 0, 10;
```

### 模板4：事务模板

```sql
START TRANSACTION;

UPDATE employee SET salary = salary + 2000, update_time = NOW() WHERE id IN (5, 6);
INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (5, 'update', '涨薪2000元', NOW());
INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (6, 'update', '涨薪2000元', NOW());

COMMIT;
-- ROLLBACK;
```

## 四、典型题与标准答案

### 题1（简答）
**问**：`varchar` 与 `char` 的区别是什么？各自的适用场景？

**答**：`varchar` 是变长字符串，定义的长度是最大长度，实际按数据长度分配空间；`char` 是定长字符串，不论数据多长都按定义长度分配空间。长度不固定的用 `varchar`（如姓名、用户名、地址）；长度固定的用 `char`（如身份证号、手机号、性别）。

### 题2（简答）
**问**：`decimal(4,2)` 表示什么？`tinyint unsigned` 适合存什么？

**答**：`decimal(4,2)` 表示定点小数，总位数为 4 位、其中小数 2 位，即整数部分最多 2 位，可存到 99.99。`tinyint unsigned` 表示无符号的极小整数（只能为正数），适合存年龄、性别、职位编号这类不会为负且范围很小的值。

### 题3（简答）
**问**：`MODIFY` 与 `CHANGE` 修改字段有什么区别？

**答**：`MODIFY` 只修改字段的数据类型和长度，不能改字段名，语法是 `ALTER TABLE 表名 MODIFY 字段名 新类型(长度);`；`CHANGE` 可以同时修改字段名和类型，语法是 `ALTER TABLE 表名 CHANGE 旧字段名 新字段名 类型(长度);`。只想改类型用 `MODIFY`，要改名用 `CHANGE`。

### 题4（SQL）
**问**：向 `employee` 表批量插入两条记录，只给 `name`、`gender`、`job`、`salary` 四个字段赋值。

**答**：
```sql
INSERT INTO employee (name, gender, job, salary) VALUES
    ('霍元甲', 1, 1, 5500),
    ('钟武迪', 1, 1, 6000);
```

### 题5（简答）
**问**：`UPDATE` 语句不写 `WHERE` 会发生什么？如何避免误操作？

**答**：不写 `WHERE` 会修改整张表的所有记录，属于高风险操作。避免方式：执行前先用相同条件写一条 `SELECT` 确认影响范围，确认无误再执行 `UPDATE`；同时按照规范同步更新 `update_time` 字段。

### 题6（简答）
**问**：`DELETE` 能否只删除某个字段的值？应该如何实现？

**答**：不能。`DELETE` 删除的是整行记录。若要"清空某字段的值"，应使用 `UPDATE` 把该字段置为 `NULL`，如 `UPDATE employee SET job = NULL WHERE id = 1;`。

### 题7（简答）
**问**：`WHERE` 与 `HAVING` 的区别（面试题）。

**答**：两点不同。① 执行时机：`WHERE` 在分组之前过滤，不满足条件的行不参与分组；`HAVING` 在分组之后对结果组过滤。② 判断条件：`WHERE` 不能对聚合函数做判断，`HAVING` 可以，如 `HAVING COUNT(*) >= 2`。执行顺序为 `WHERE` → 聚合函数 → `HAVING`。

### 题8（简答）
**问**：聚合函数统计时对 NULL 如何处理？统计总人数为什么推荐 `COUNT(*)`？

**答**：聚合函数会忽略 NULL，NULL 不参与统计。例如 `COUNT(job)` 不会把 `job` 为 NULL 的行算进去，而 `COUNT(id)`（主键非空）才是总行数。`COUNT(*)` 统计的是行数，不受某列空值影响，且 MySQL 底层对其做了优化，所以推荐使用。

### 题9（简答）
**问**：每页显示 8 条，查询第 5 页的 SQL 中 `LIMIT` 应怎么写？请写出公式。

**答**：起始索引 =（查询页码 - 1）× 每页显示记录数 =（5 - 1）× 8 = 32，所以写 `LIMIT 32, 8;`。起始索引从 0 开始，第 1 页可省略起始索引，直接写 `LIMIT 8;`。

### 题10（简答）
**问**：事务的四大特性是什么？请逐一说明。

**答**：ACID。① 原子性 Atomicity：事务内的一组 SQL 是不可分割的工作单元，要么全部成功，要么全部失败。② 一致性 Consistency：事务完成后数据必须处于一致性状态，执行前后都满足业务约束。③ 隔离性 Isolation：多个用户并发访问时，一个事务不能被其他事务干扰，一个事务的成功或失败对其他事务没有影响。④ 持久性 Durability：事务一旦提交或回滚，对数据库的改变是永久的，即使数据库异常重启数据依然存在。

### 题11（SQL）
**问**：查询薪资高于 10000 的男性员工（`gender = 1`）的姓名与薪资，按薪资降序排列。

**答**：
```sql
SELECT name, salary
FROM employee
WHERE salary > 10000 AND gender = 1
ORDER BY salary DESC;
```

### 题12（SQL）
**问**：统计每个职位的员工人数与平均薪资，只保留人数大于等于 3 的职位，并按人数降序排列。

**答**：
```sql
SELECT job, COUNT(*) AS 人数, AVG(salary) AS 平均薪资
FROM employee
GROUP BY job
HAVING COUNT(*) >= 3
ORDER BY COUNT(*) DESC;
```

### 题13（SQL）
**问**：用事务完成"给 id 为 5、6 的员工各涨薪 2000 元，并写入操作日志"，写出完整事务语句。

**答**：
```sql
START TRANSACTION;

UPDATE employee SET salary = salary + 2000, update_time = NOW() WHERE id IN (5, 6);

INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (5, 'update', '涨薪2000元', NOW());
INSERT INTO employee_log (employee_id, operation, note, create_time)
VALUES (6, 'update', '涨薪2000元', NOW());

COMMIT;
-- 任一步失败则执行 ROLLBACK;
```

## 五、易错点清单

| 易错点 | 正确做法 |
|---|---|
| 认为 `varchar(50)` 一定占 50 个字符空间 | `varchar` 按实际长度分配，`char` 才按定义长度分配 |
| 用 `char` 存长度不固定的姓名、地址 | 长度不定用 `varchar`，长度固定才用 `char` |
| 年龄字段用 `int signed`，能存负数 | 不会为负且值小，用 `tinyint unsigned` |
| 金额、分数用浮点类型导致精度丢失 | 用 `decimal(M, D)` 定点小数 |
| 混淆 `MODIFY` 与 `CHANGE` | 只改类型用 `MODIFY`，改字段名用 `CHANGE` |
| `DROP TABLE` 以为只删数据 | 表结构和数据一起删除，且不可恢复 |
| 全部字段插入时值个数与字段数不一致 | 值顺序与个数必须与表字段一一对应 |
| 插入字符串、日期不加引号 | 字符串与日期必须用单引号包起来 |
| 批量插入写成一条一个 `INSERT` | 一条语句多个括号，括号间用逗号分隔 |
| `UPDATE` / `DELETE` 漏写 `WHERE` | 先用 `SELECT` 验证范围，再执行写操作 |
| 修改数据忘记更新 `update_time` | 同步 `SET update_time = NOW()` |
| 用 `DELETE` 清空某个字段的值 | 用 `UPDATE 表名 SET 字段 = NULL WHERE ...` |
| 用 `= NULL` 或 `!= NULL` 查空值 | 必须用 `IS NULL` / `IS NOT NULL` |
| 用 `WHERE COUNT(*) > 2` 过滤聚合结果 | 聚合条件放在 `HAVING` 中 |
| `BETWEEN a AND b` 以为不含边界 | 两端都包含，等价于 `>= a AND <= b` |
| 分组后还查询非分组、非聚合字段 | 只查分组字段和聚合函数 |
| `ORDER BY` 多字段顺序写反 | 先按第一字段排，相同时才按第二字段排 |
| 分页起始索引从 1 开始算 | 从 0 开始，`(页码 - 1) × 每页条数` |
| 以为 MySQL 事务默认手动提交 | 默认自动提交，需手动控制时先 `START TRANSACTION` |
| 事务出错后不 `ROLLBACK` 就继续操作 | 任一操作失败立即回滚，保证原子性 |

## 六、一句话记忆卡

- 变长用 `varchar`，定长用 `char`，长文本用 `text`。
- `decimal(4,2)`：总 4 位、小数 2 位；`unsigned` 只能存正数。
- 只要年月日用 `date`，要时分秒用 `datetime`，当前时间用 `NOW()`。
- 看表三连：`SHOW TABLES`、`DESC 表名`、`SHOW CREATE TABLE 表名`。
- 改表四动作：`ADD` 加字段、`MODIFY` 改类型、`CHANGE` 改名、`DROP` 删字段。
- 增删改口诀：`INSERT INTO` 增、`UPDATE SET` 改、`DELETE FROM` 删，条件全靠 `WHERE`。
- 查询七段式：`SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY → LIMIT`。
- 空值判断：`IS NULL` / `IS NOT NULL`，绝不写 `= NULL`。
- 模糊查询：`%` 任意多个字符，`_` 一个字符。
- 聚合五兄弟：`COUNT`、`SUM`、`MAX`、`MIN`、`AVG`，全都忽略 NULL。
- 分组过滤：分组前用 `WHERE`，分组后用 `HAVING`，`HAVING` 才能判断聚合。
- 排序：`ASC` 默认升序，`DESC` 降序，多字段按书写顺序生效。
- 分页：`LIMIT 起始索引, 条数`，起始索引 =（页码 - 1）× 每页条数。
- 事务三步：`START TRANSACTION` → 业务 SQL → `COMMIT` / `ROLLBACK`。
- ACID：原子性、一致性、隔离性、持久性。
