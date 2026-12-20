# bazi-almanac · 私人黄历生成器

按一个人的四柱，生成一份**每日宜忌**的单文件 HTML 日历。
离线可打开、可打印、点击翻页、带正字进度和里程碑倒计时。

> 它回答「今天该做什么、先别做什么」，**不预测**「哪天会出事」。

## 目录

```
bazi-almanac/
├── SKILL.md                  ← 主入口：五条铁律、工作流、页面必备六件事、硬约束
├── README.md                 ← 本文件
├── references/
│   ├── persona.md            ← 当前这个盘（辛巳·辛丑·丙申·壬辰）的参数导读
│   └── rulebook.md           ← 算法细则：四层叠加、优先级、校验、边界
└── scripts/
    ├── config.py             ← 个人参数面板（十节，唯一事实来源）
    ├── almanac.py            ← 算法层：日柱→十神→日支关系→建除→宜忌 + 校验
    └── build.py              ← 渲染 + 命令行入口
```

## 用法

在 `scripts/` 目录下执行，或 `cd` 到 skill 根目录后用 `scripts/build.py`：

```bash
# 按 config 里的起止（2026-12-20 ~ 2027-04-19）生成
python scripts/build.py --out "D:/.../2026冬_2027春_私人黄历.html"

# 换一段
python scripts/build.py --start 2027-01-01 --end 2027-03-31 --out 一至三月.html

# 只校验，不写文件
python scripts/build.py --check

# 指定哪一天算「今天」（默认系统当天）
python scripts/build.py --today 2027-02-04

# 起止换到 config 范围之外时，记得先往 config.MONTHS 里补月令
```

用 `python scripts/build.py --help` 看参数。

## 页面长什么样

- 顶部：四柱（逐字五行配色）+ 三块里程碑倒计时（2/4 立春、3/6 癸卯、4/17 结课）
- 进度条 + 正字墙：点一张卡 = 翻过一天，卡片变灰、正字多一笔，写 localStorage
- 每一天一张卡：
  - 日期 · 星期 · 干支（木绿火红土黄金灰水蓝）· 十神 · 日支关系 · 建除
  - 宜 7–9 项 / 忌 4–7 项（悬停 = 具体动作）
  - 今天可以做 / 今天先别做（各三条）
  - 为什么（十神 → 日支 → 月令，每层人话）
- 节点日金边、大节点更亮、假期浅黄底、每月一句标语

## 三个脚本的分工

| 文件 | 改它的时机 |
|---|---|
| `config.py` | 换人、换盘、换时间段、改节点、改词条 |
| `almanac.py` | **一般不用动**。算法；除非要加新的一层判断 |
| `build.py` | **一般不用动**。渲染与命令行；除非要改页面样式 |

## 怎么改

1. **延长时间段**：先往 `config.MONTHS` 补新月令（每月首尾必须相接），再改 `START / END` → 跑 `build.py`。
2. **校正出生时间**：改 `PILLARS` 与 `PILLAR_ZHI`，同时检查 `REL_Y/REL_J` 的键（与 `rel_of()` 返回值一致）、`WHY_REL` 里的具体地支。
3. **换人**：见 `SKILL.md` §5——几乎全改，尤其 `WHY_TEN` 里「木来生你的火」这类相对日主的表述。
4. **改节点**：`KEY` / `BIG_DAYS` / `HOLIDAY` / `MILESTONE_CARDS`。**只放不会变的事**，不要放课程进度。

## 校验

`build.py` 每次都会跑 `almanac.validate()`：
宜非空、忌非空、宜忌互斥、宜 ≤ 9 且 忌 ≤ 7。
输出「校验：通过」才交付。已知坑见 `references/rulebook.md` §5。

## 版本

- **v1.0**（2026-12-20）：把之前生成黄历用的两份临时脚本（`gen_almanac4.py` 负责算、`make_html5.py` 负责渲染，已删）合并而来。
  - 合并为 `config.py` + `almanac.py` + `build.py`
  - 「今天」改为动态取系统当天（可 `--today` 覆盖）
  - 起止、输出路径改为命令行参数；总天数不再写死
  - 加入 `validate()` 自动校验
  - 修一处笔误：财日的忌词「动工」→「动土」（与词表统一；涉及 22 天，其余 99 天与原版逐字一致）

## 与 my-planner 的关系

参数同源（同一个人的盘）。改盘时两处一起改：
`my-planner/references/core-profile.md` 与 `bazi-almanac/scripts/config.py`。
这个 skill 只负责「按日宜忌」，不做咨询、不做取舍——那些回 my-planner。
