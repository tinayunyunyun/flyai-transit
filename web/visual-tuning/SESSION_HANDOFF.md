# FlyAI Transit — 会话交接文档

## 项目位置
`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`

## 项目背景
FlyAI Transit 是一个智能中转助手，为旅客生成机场转机指引。有两种模式：
- **常规模式 (Mode A)**: 完整转机指引（步骤/出入境/行李/话术/娱乐）
- **延误模式 (Mode B)**: 航班延误应急指引（加急步骤+内嵌话术/改签航班/紧急话术）

技术栈：Python FastAPI 后端 + Next.js 14 前端（`web/share/`），部署为 share page。

## 已完成的工作（S3 + S3.1 + S3.2）

### S3：延误模式基础组件
- 新增 `RebookingSection.tsx` 改签选择组件
- 所有 Section 组件增加 `mode` prop 支持延误变体
- `PlanView.tsx` 拆分为 `TransitView` + `DelayView`
- 新增 warning/danger CSS tokens 和延误模式样式
- `tokens.css` 新增 `--warning-*` / `--danger-*` 色值
- `globals.css` 新增约 200 行延误模式 CSS

### S3.1：展示逻辑修复（11 项）
**后端 Python（4 文件）：**
- `app/models.py` — PlanRequest 补 `is_interline`；AlternativeFlight 补 `arrival_iata`
- `app/core/compose.py` — judge_baggage() 补传 `is_interline` 参数
- `app/fetchers/aviationstack.py` — _to_alternative_flight() 补传 `arrival_iata`
- `app/core/delay.py` — fallback AlternativeFlight 补传 `arrival_iata`

**前端（11 文件）：**
- `BaggageSection.tsx` — 移除官方标签+依据文本，改为联程/非联程文案
- `ImmigrationSection.tsx` — 领事馆卡片加 SourceBadge
- `PlanView.tsx` — 延误模式完全移除 EntertainmentSection
- `RebookingSection.tsx` — 出发列改日期+时间合并，新增目的地列
- `HeroSection.tsx` — 卡片可点击滚动 + 条件显示
- `StickyNav.tsx` — 动态阈值（hero 底部后才出现）
- `CommunicationSection.tsx` — 导出 SCENARIOS/DELAY_SCENARIOS
- `StepsSection.tsx` — 新增 StepPhraseCards 子组件，步骤 1-4 各嵌入对应话术
- `globals.css` — 新增 .step-phrase-cards 系列样式
- `types/plan.ts` — AlternativeFlight 加 arrival_iata
- `mocks/plan_doh_delay.json` — 3 个航班加 arrival_iata: "LHR"

### S3.2：视觉一致性修复（6 项）
- `HeroSection.tsx` — badge 统一为 "FLY.AI 智能中转指南"（不再区分延误），verdict 标签移除
- `types/plan.ts` + `mapPlanToSections.ts` + `plan_doh.json` — 常规模式支持 rush_steps（加急版切换）
- `StepsSection.tsx` — 延误模式移除常规/加急 toggle（直接展示加急版）
- `RebookingSection.tsx` — 目的地中英文显示（"伦敦 LHR"），IATA_CITY_ZH 映射表

## 当前验证状态
- **pytest**: 338 passed ✓
- **TypeScript**: 0 新增错误（pre-existing 错误在 AlternativeFlightList.tsx 等未触碰文件中）
- **Preview**: 常规模式和延误模式均渲染正常

## Visual-Tuning 沙盒
位置：`web/visual-tuning/`
- `transit-demo.html` — 常规模式静态 HTML（S3.2 版本）
- `delay-demo.html` — 延误模式静态 HTML（S3.2 版本）

### ⚠️ 已知问题：HTML 图片为 Unsplash 占位
visual-tuning HTML 是独立静态文件，双击通过 `file://` 协议打开，**无法加载项目本地图片**（`/images/doh/*.jpg`）。因此：
- Hero 背景、步骤图片、娱乐图片均使用 Unsplash 占位 URL
- **React 源码中的图片路径是正确的**（`imageResolver.ts` → `/images/doh/arrivals.jpg` 等），通过 Next.js dev server 渲染时图片正常

**解决方案选择（下一个会话可执行）：**
1. 将项目图片转为 base64 内嵌到 HTML 中（文件会变大但图片准确）
2. 通过 `python3 -m http.server` 从项目根目录启动本地服务器，HTML 中用相对路径
3. 接受 HTML 用占位图，以 Next.js dev server 预览为准

## 项目关键文件地图

### 后端
```
app/
├── api.py                      — FastAPI 路由（POST /v1/plan, /v1/delay, GET /plan/{id}）
├── models.py                   — Pydantic 数据模型
├── core/
│   ├── compose.py              — 计划编排（compose_transit_plan / compose_delay_plan）
│   ├── baggage.py              — 行李判定三级逻辑
│   └── delay.py                — 延误评估 + 备选航班
└── fetchers/
    └── aviationstack.py        — 航班数据获取 + AlternativeFlight 构建
```

### 前端
```
web/share/
├── app/
│   ├── globals.css             — 全部组件样式（含延误模式 CSS）
│   └── plan/[id]/
│       ├── page.tsx            — SSR 页面（加载 mock 或 API 数据）
│       └── PlanView.tsx        — TransitView + DelayView 主视图
├── components/sections/
│   ├── HeroSection.tsx         — Hero 卡片（可点击/条件显示）
│   ├── StepsSection.tsx        — 步骤（常规/加急 + 内嵌话术卡）
│   ├── RebookingSection.tsx    — 改签航班表（7 列含中英文目的地）
│   ├── CommunicationSection.tsx — 沟通话术（导出 SCENARIOS/DELAY_SCENARIOS）
│   ├── BaggageSection.tsx      — 行李判定（联程/非联程文案）
│   ├── ImmigrationSection.tsx  — 出入境（双官方标签）
│   ├── EntertainmentSection.tsx — 娱乐（hideLocalAttractions prop）
│   ├── StickyNav.tsx           — 导航栏（动态阈值）
│   └── BottomBar.tsx           — 底栏（延误红色 CTA）
├── components/SourceBadge.tsx  — 官方/经验/待确认 标签
├── lib/
│   ├── imageResolver.ts        — 图片路径映射
│   └── mapPlanToSections.ts    — Plan → Section Props 映射
├── styles/tokens.css           — 设计令牌
├── types/plan.ts               — TypeScript 类型定义
├── mocks/
│   ├── plan_doh.json           — 常规模式 mock 数据
│   └── plan_doh_delay.json     — 延误模式 mock 数据
└── public/images/
    ├── doh/                    — DOH 机场图片（hero-banner, arrivals, departures 等）
    ├── doha-attractions/       — 多哈景点图片
    └── airplane-a350.png       — 飞机素材
```

### Visual-Tuning 沙盒
```
web/visual-tuning/
├── transit-demo.html           — 常规模式独立 HTML
├── delay-demo.html             — 延误模式独立 HTML
└── SESSION_HANDOFF.md          — 本文档
```

## 下一步可能的工作
1. **视觉精调** — 在 visual-tuning HTML 或 dev server 中微调颜色/间距/字体，确认后同步回源码
2. **HTML 图片问题** — 用 base64 内嵌或本地服务器解决占位图问题
3. **重新生成 HTML** — 每次源码改动后需重新生成 visual-tuning HTML（当前版本为 S3.2）

## Dev Server 启动方式
```bash
cd flyai-transit/web/share && npm run dev
# 访问 http://localhost:3000/plan/doh-demo（常规）
# 访问 http://localhost:3000/plan/doh-delay-demo（延误）
```

或通过 `.claude/launch.json` 配置的 `transit-share`（端口 3847）。
