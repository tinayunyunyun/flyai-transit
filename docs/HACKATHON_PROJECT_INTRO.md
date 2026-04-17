# FlyAI Transit — 国际中转智能助手

> 给首次中转的中国旅客，一个诚实、可视、可分享的国际中转行动方案。

| 指标 | |
|-----|---|
| 产品状态 | S3.2 已交付，可运行 |
| 测试 | pytest 338 passed（零 API 消耗） |
| Phase 1 | DOH 多哈哈马德国际机场（555 行深度知识库） |
| MVP 工期 | 3～7 天 |
| AI 开发成本 | $2.60（多会话 DAG 编排） |
| 开发方式 | 非程序员 + Claude Code |

---

## 1. 问题

**1.8 亿** 中国年出境人次，**44%** 远程航班经由中转，**市面中文可视化中转产品：0**。

| 现状 | 后果 |
|------|------|
| 签证/行李/排队信息散落在 5+ 来源 | 旅客拼凑 40 分钟拼不出结论 |
| 问 AI"要不要出入境" | 得到自信的错误答案（AI 幻觉） |
| 小红书搜"多哈转机" 500+ 帖子 | 越看越矛盾，出发前还是没底 |

**核心矛盾**：签证错误的后果是被遣返，不是看错天气。现有 AI 工具无法区分"规则"和"猜测"。

---

## 2. 方案概述

用户输入两个航班号 → FlyAI Transit 自动查询航班/签证/行李/排队数据 → 生成带可信标注的可视化行动方案 → 链接/截图分享给旅伴。

### 双模式

| | Mode A 常规 | Mode B 延误应急 |
|---|---|---|
| 触发 | 正常转机 | 前航班延误 |
| 模块 | 步骤 · 出入境 · 行李 · 航站楼 · 话术 · 娱乐 | 加急步骤 · 延误裁决 · 改签航班 · 紧急话术 |
| 输出 | 6 模块完整指引 | 4 模块紧急响应 |
| 产品形态 | CLI + Web + API（三种形态共享同一后端） | 同左 |

### 信任架构（核心差异化）

每条输出信息必须标注来源类型，四级决策流：

| 优先级 | 数据源 | 标注 | 说明 |
|--------|--------|------|------|
| 1（最高） | `knowledge/` 人工审核硬规则 | 🟢 规则 | MCT、签证白名单、官方设施数据 |
| 2 | 实时 API（Aviationstack、机场数据） | 🟢 规则 | 航班状态、排队时间，附 `fetched_at` 时间戳 |
| 3 | `knowledge/experiences/` 经验语料 | 🟡 经验 | 小红书/旅客博客 curated，附原帖链接 |
| 4（兜底） | 无数据 | ⚪ 未知 | 输出"请以航司柜台/机场官方为准" |

**签证特殊规则**：签证信息只允许从第 1 级或第 4 级输出，禁止从第 2、3 级推导签证结论。白名单未命中 → 直接推"以官方为准"，严禁 LLM 自由发挥。

所有业务模型继承 `SourcedModel`：
```python
class SourcedModel(BaseModel):
    source_type: "rule" | "experience" | "unknown"
    source_url: str | None      # 官方页面 / 原帖链接
    fetched_at: datetime | None  # 数据获取时间
```

---

## 3. 技术架构

### 整体数据流

```
用户输入（航班号 + 可选参数）
      │
      ▼
┌─ Backend (Python 3.11 + FastAPI) ───────────────┐
│                                                  │
│   compose.py 编排器                               │
│     ├── mct.py      最短中转时间算法              │
│     ├── visa.py     签证白名单查询                │
│     ├── baggage.py  行李三层判断                  │
│     └── delay.py    延误裁决 + 改签推荐           │
│                                                  │
│   fetchers/（实时数据获取）                        │
│     ├── aviationstack.py  航班状态/延误/备选航班  │
│     ├── airport_maps.py   航站楼地图 (ifly.com)  │
│     ├── queues.py         排队时间               │
│     └── cache.py          磁盘缓存 + grace 降级  │
│                                                  │
│   knowledge/（人工审核数据）                       │
│     ├── airports/doh.md       555 行深度知识      │
│     ├── visa_whitelist.json   签证规则白名单      │
│     └── experiences/          旅客经验语料        │
└──────────────────────────────────────────────────┘
      │ REST API (JSON)
      ▼
┌─ Frontend (Next.js 14 + TypeScript) ────────────┐
│  10 React 组件 · 双模式渲染 · Framer Motion 动效 │
│  /plan/{id} 分享链接 · 24h 过期                  │
└──────────────────────────────────────────────────┘
      │
      ▼
┌─ CLI (Python Click) ────────────────────────────┐
│  pipx install flyai-transit                      │
│  JSON stdout · 任何 AI agent 可调用              │
└──────────────────────────────────────────────────┘
```

### 技术栈

| 层 | 选型 | 说明 |
|---|---|---|
| 后端 | Python 3.11 + FastAPI + Pydantic v2 | 异步 HTTP，严格数据校验，source 标注内置于 schema |
| 前端 | Next.js 14 + TypeScript + Framer Motion | SSR 渲染，双模式组件切换，入场动效 |
| CLI | Click 8.1 + pipx | 全局安装，JSON stdout，可被 Claude/Cursor 等 agent 调用 |
| 航班数据 | Aviationstack API | 航班状态、延误、登机口、备选航班、实时位置 |
| 机场地图 | ifly.com (HTML 解析) | 375+ 机场航站楼地图，24h 缓存 |
| 排队数据 | flightqueue.com (HTML 解析) | 8000+ 机场安检/入境等待时间，5min 缓存 |
| 缓存 | diskcache | 磁盘持久化，TTL + grace 降级（upstream 失败时返回过期数据） |
| 测试 | pytest + pytest-asyncio | 338 tests，100% 基于 golden fixture，零 API 消耗 |

---

## 4. API 接口

Base URL: `http://localhost:8000`

### POST /v1/plan — 生成中转方案（Mode A）

**Request:**
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `inbound_flight` | string | 是 | 到达航班 IATA 代码，如 "QR123" |
| `outbound_flight` | string | 是 | 出发航班 IATA 代码，如 "QR570" |
| `transit_airport` | string | 是 | 中转机场 IATA 代码，如 "DOH" |
| `flight_date` | string | 否 | 日期 YYYY-MM-DD，默认今天 |
| `nationality` | string | 否 | 国籍 ISO 代码，用于签证判断 |
| `has_checked_baggage` | bool | 否 | 是否有托运行李 |
| `baggage_tag_destination` | string | 否 | 行李条上的最终目的地 |
| `separate_ticket` | bool | 否 | 是否为分开购票（非联程） |
| `is_codeshare` | bool | 否 | 是否代码共享航班 |

**Response (TransitPlan) 关键字段:**
| 字段 | 说明 |
|------|------|
| `plan_id` | 唯一方案 ID |
| `transit_duration_minutes` | 总中转时间（分钟） |
| `time_pressure` | 时间压力：`relaxed` / `normal` / `tight` |
| `mct` | 最短中转时间对象（`mct_minutes`, `actual_need_minutes`, `buffer_minutes`, `time_pressure`） |
| `immigration` | 出入境判断（`required: bool`, `reason`, source 标注） |
| `visa_check` | 签证检查（`verdict`, `conditions[]`, `confidence`, `disclaimer`, source 标注） |
| `baggage_decision` | 行李决策（`verdict`, `judgment_level: 1-3`, `how_to_confirm`, source 标注） |
| `steps[]` | 转机步骤数组（`step_number`, `title`, `description`, `estimated_minutes`, `follow_signs`） |
| `queues[]` | 排队信息（`checkpoint`, `wait_minutes`, `signal_type`） |
| `concourse_mapping` | 登机口→Concourse 映射 |
| `cards[]` | 前端卡片数组（`card_type`, `title`, `visible`, `data`） |
| `share_url` | 24h 有效的分享链接 |

### POST /v1/delay — 延误应急方案（Mode B）

**Request:** 同 `/v1/plan`，额外必填 `delay_minutes: int`（延误分钟数）

**Response (DelayPlan) 关键字段:**
| 字段 | 说明 |
|------|------|
| `verdict` | 裁决：`can_make_it` / `unlikely` / `impossible` |
| `delay_minutes` / `remaining_transit_minutes` | 延误/剩余中转时间 |
| `rush_steps[]` | 加急步骤数组 |
| `alternative_flights[]` | 备选航班（`flight_iata`, `airline_name`, `scheduled_departure`, `same_airline`, `rebooking_note`） |
| `live_position` | 实时飞机位置（经纬度/高度/速度，仅 `flight_status=="active"` 时返回） |

### POST /v1/baggage — 独立行李判断

**Response (BaggageDecision):**
`verdict` (`likely_through` / `recheck_required`) + `judgment_level` (1-3) + `how_to_confirm` + source 标注

### GET /plan/{plan_id} — 查询已生成方案

返回缓存的 TransitPlan 或 DelayPlan（24h TTL），404 表示过期或不存在。

---

## 5. 核心算法

### MCT（最短中转时间）

```
actual_need = walk_time + queue_time + 30min 登机截止
time_pressure:
  relaxed  → transit_duration > max(mct, actual_need) × 2.0
  normal   → × 1.0 ~ 2.0
  tight    → < × 1.0
```

**DOH 专属**：5 个 Concourse (A-E) 的步行矩阵——同侧 3-6min，中间连接 2-8min，跨侧 10-14min（含 APM 自动人行系统 90 秒）。无 MCT 数据时降级为固定阈值（充裕 >120min / 正常 60-120min / 紧张 <60min）。

### 延误裁决

```
remaining_transit = original_transit - delay_minutes

CAN_MAKE_IT  → remaining > actual_need + 15min buffer
UNLIKELY     → actual_need < remaining ≤ actual_need + 15min
IMPOSSIBLE   → remaining < actual_need → 推荐改签航班
```

改签航班优先级：同航司直飞 > 同联盟 > 其他航司。`unlikely` 和 `impossible` 裁决必须返回 `alternative_flights[]`。

### 行李三层判断

| 层级 | 数据源 | 判定逻辑 | 可信度 |
|------|--------|---------|--------|
| Tier 1 | 柜台确认 + 行李条 | 行李条最终目的地代码 = 终点 → `likely_through` | 最高 |
| Tier 2 | 联程票/联运协议 | 同一订单 + 航司联运 → `likely_through`（附条件） | 中等 |
| Tier 3 | 通用经验 | 信息不足 → 默认 `recheck_required` + 教用户看行李条 | 最低 |

**冲突规则**：物理行李条 + 面对面柜台确认 > 所有数字/口头来源。每条回复必须附带"如何确认"指引。

### 签证白名单

`visa_whitelist.json` 按 `airport_iata + nationality + transit_hours` 索引。每条 `VisaRule` 包含 `conditions[]`、`verdict`、`confidence`（high/medium/low）、`source_urls[]`。

DOH 96h TWOV 条件：有效护照 + 确认续程票 + ≤96h + 经哈马德国际机场出入。输出必须包含完整条件列表 + 免责声明。

禁止输出："Shore Pass"（邮轮概念）、无条件签证豁免声明、无白名单引用的签证结论。

---

## 6. 数据源与缓存策略

### 数据源

| 数据源 | 用途 | 配额 | 缓存 TTL |
|--------|------|------|----------|
| Aviationstack API | 航班状态/延误/登机口/备选航班/实时位置 | 100次/月（Phase 1 限 5次/天） | 10min + 1h grace |
| ifly.com | 航站楼地图（HTML 解析） | 无限（公开页面） | 24h |
| flightqueue.com | 安检/入境排队时间（HTML 解析） | 无限（公开页面） | 5min |
| knowledge/ 目录 | MCT/签证/设施/经验 | 人工维护 | 无缓存（静态文件） |

### Aviationstack 三层配额保护

```
Layer 1: AVIATIONSTACK_USE_FIXTURE=1（默认开启）→ 读 golden fixture，零 API 消耗
Layer 2: diskcache TTL=600s → 10 分钟内同一查询只调一次 API
Layer 3: MAX_CALLS_PER_DAY=5 硬限制 → 超额时尝试 grace cache（1h 过期数据）→ 再失败抛 QuotaExceededError
```

### 缓存降级链

```
Fixture → 磁盘缓存（fresh）→ API 调用 → API 失败/超额 → 磁盘缓存（grace, 1h stale）→ QuotaExceededError
```

缓存基于 diskcache，跨进程重启持久化。Key 格式：`{module}.{function}:{args}:{kwargs}`。

---

## 7. DOH 多哈深度覆盖

| 维度 | 数据 |
|------|------|
| 年旅客量 | 5270 万（2024, +15% YoY） |
| 全球排名 | Skytrax #2（2025），中东连续 11 年第一 |
| 结构 | 单航站楼，5 Concourse (A-E) |
| 免签 | 96h 过境免签（中国护照，条件严格） |
| 中国航线 | +87% 增长（最快增长区域） |
| 知识库 | 555 行深度文档 |

**Gate 前缀 → Concourse 映射**：DOH 无 terminal 编号，Aviationstack 返回 `departure.terminal = null`（非异常）。Gate 字母前缀即 Concourse：`C18` → Concourse C #18。范围格式 `"3-6"` 标记为 `is_range=True`，Concourse 未知。

**Concourse 功能分区**：A（区域航线）、B（远程欧美，灯熊雕塑）、C（远程亚太非，免税集中，ORCHARD 热带花园）、D（合作伙伴航司）、E（低成本/包机）。分区为一般规律，实际登机口动态分配，需季度审查。

**为什么选 DOH**：单航站楼规则清晰 → 适合验证信任架构 → 96h 免签有签证场景代表性 → 中国飞欧/非核心枢纽 → 卡航快速扩张。打穿一个机场验证分层有效，再复制到全球。

---

## 8. 前端与 CLI

### 前端组件（Next.js 14）

| 组件 | 说明 |
|------|------|
| HeroSection | 航线信息 + 时间压力 badge + 滚动锚点 |
| StepsSection | 分步动线（常规/加急切换），内嵌话术卡 |
| ImmigrationSection | 出入境判断，双 badge 标注 |
| BaggageSection | Tier 1/2/3 判断 + 行李条识别指引 |
| TerminalSection | 航站楼地图嵌入 |
| CommunicationSection | 场景化中英双语话术 |
| EntertainmentSection | 候机设施（延误模式隐藏） |
| RebookingSection | 改签航班表格，7 列（仅 Mode B） |
| SourceBadge | 🟢规则 / 🟡经验 / ⚪未知 通用组件 |
| StickyNav + BottomBar | 固定导航 + 延误紧急 CTA |

分享：`/plan/{id}` 独立链接（24h 有效），截图分享到微信群/朋友圈/小红书。

### CLI

```bash
# 安装
pipx install flyai-transit

# 常规模式
flyai-transit plan --in QR870 --out QR007 --via DOH --nationality CN

# 延误模式
flyai-transit delay --in QR870 --out QR007 --via DOH --delay 45

# 行李查询
flyai-transit baggage --in QR870 --out QR007 --via DOH --tag-dest LHR --separate-ticket
```

输出 JSON stdout，可 pipe 到 `jq` 或被 Claude/Cursor/Windsurf 等 AI agent 直接调用。

环境变量：`AVIATIONSTACK_USE_FIXTURE=1`（开发默认，零 API 消耗）、`AVIATIONSTACK_API_KEY`、`MAX_CALLS_PER_DAY=5`。

---

## 9. 测试与质量

| 维度 | 数据 |
|------|------|
| 单元测试 | 338 passed（14 文件 · 301 函数 · 3618 行） |
| Eval 场景 | 4 个端到端（常规 / 延误 / 行李 / 签证回归） |
| API 消耗 | 0（全部基于 golden fixture） |
| 质量红线 | 输出禁止绝对化表述 · 签证未命中 → 直推"以官方为准" · 每条信息携带 source 标注 |

Eval 场景支持 JSON 断言：`exists`, `equals`, `contains`, `not_contains`, `non_empty_list`, `gt`, `lt_field` 等操作符。

---

## 10. 开发方法：Vibe Engineering

非程序员 + Claude Code 驱动的全栈产品。多会话 DAG 编排：

```
S1 [Opus]   架构契约 + Pydantic Schema
  ├─→ S2 [Sonnet]  Backend Core（5 业务模块）
  ├─→ S3 [Sonnet]  Fetchers + Cache（4 数据源）
  ├─→ S4 [Sonnet]  DOH 知识 curate（555 行）
  └─→ S5 [Sonnet]  Web 前端（10 组件 + 动效）
           └─ S2-S5 ──→ S6 联调 + Eval
                          └─→ S7 [Haiku] 文档
```

| | 单会话 | 多会话 DAG | 提升 |
|---|---|---|---|
| Token | ~450k | ~270k | -40% |
| 费用 | ~$6.75 | $2.60 | -61% |
| 墙钟 | ~12h | ~5h | -58% |

**模型分层**：架构用 Opus（贵但只用一次），实现用 Sonnet（性价比），文档用 Haiku（最便宜）。S2-S5 可并行执行。

---

## 11. 商业路径

```
中转指引（建立信任）→ 导购推荐（引导流量）→ 交易闭环（产生收入）
```

| 阶段 | 内容 | 产出 |
|------|------|------|
| Phase 1 | DOH 深度覆盖 | MVP 全栈（CLI + Web + API） |
| Phase 2 | Tier-1 5 机场拓展 | 真实用户验证，上架分发 |
| Phase 3 | 飞猪 API 对接 | 信息→导购（机票/酒店/保险） |
| Phase 4 | 从工具到平台 | 用户体系 · 推送 · 数据引擎 |

**传播飞轮**：产品输出即社交内容 → 截图/链接分享到微信群/朋友圈/小红书 → 从小红书获取经验数据反哺知识库。

---

## 12. 运行方式

```bash
# 1. 安装后端
cd flyai-transit && python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# 2. 启动 API 服务
AVIATIONSTACK_USE_FIXTURE=1 uvicorn app.api:app --reload --port 8000
# → http://localhost:8000/health → {"status":"ok","version":"0.1.0"}

# 3. 生成中转方案
curl -s -X POST http://localhost:8000/v1/plan \
  -H "Content-Type: application/json" \
  -d '{"inbound_flight":"QR870","outbound_flight":"QR007","transit_airport":"DOH","nationality":"CN"}' \
  | python3 -m json.tool

# 4. 启动前端
cd web/share && pnpm install && pnpm dev
# → http://localhost:3000/plan/doh-demo

# 5. 运行测试
AVIATIONSTACK_USE_FIXTURE=1 pytest tests/ -q  # → 338 passed
```
