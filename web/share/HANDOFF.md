# S5 Web 前端分享页 — Agent 交接文档

> 生成时间：2026-04-11 | 上一 Agent 会话完成到：设计方案确认 + HTML Preview 生产级页面

---

## 1. 项目背景

`flyai-transit` 的 C 端分享页。用户点开 `/plan/{id}` 看到 7 张卡片（结论/分步动线/航站楼地图/排队/时间预算/行李/离线信息）+ 可选延误卡。

- **仓库根目录：** `/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`
- **工作目录：** `web/share/` — 你的唯一工作目录
- **技术栈：** Next.js 14 + TypeScript + Tailwind CSS + Framer Motion + html2canvas

---

## 2. 当前状态 — 已完成的工作

### 2a. Next.js 项目（初版，视觉待更新）
`web/share/` 已有一个可运行的 Next.js 项目：
- `pnpm install && pnpm build` 零退出码 ✅
- `pnpm dev` 后 `http://localhost:3000/plan/doh-demo` 可访问 ✅
- 类型定义：`types/plan.ts`
- Mock 数据：`mocks/plan_doh.json`（Mode A）、`mocks/plan_doh_delay.json`（Mode B + 3 个备选航班）
- 8 个组件在 `components/cards/`，3 个共享组件

**问题：这些组件用的是初版视觉（极丑，用户原话），需要用新设计系统重写。**

### 2b. 设计探索历程（16 个 preview HTML 文件）
用户经历了 3 轮设计探索：
- 第 1 轮：基准方案 v1/v2（`preview-design-direction.html` / `preview-design-v2.html`）
- 第 2 轮：8 个风格（`preview-fd-a/b`, `preview-uiux-a/b`, `preview-bold-a/b`, `preview-od-a/b`）
- 第 3 轮：6 个增强版（`preview-fd-a-animate/delight`, `preview-uiux-a-animate/delight`, `preview-bold-a-animate/delight`）
- Impeccable 版：`preview-uiux-a-impeccable.html`
- 生产级完整版（Luxury Editorial）：`preview-production.html`

### 2c. 最终确认设计 ⭐
**用户选择了 Cinematic Widescreen 浅色版，经过 /plan-design-review + /design-review + /critique 审查后修复了 5 个关键问题。**

**当前最终文件：**
```
preview-production-cinematic.html    ← 最终确认版（831 行）
preview-production-cinematic-v1.html ← 修复前备份
```

### 2d. 设计系统核心参数（从最终 HTML 提取）

**字体：**
- Display: `Bebas Neue`（IATA 码、section 标题）
- Body: `Barlow Semi Condensed`（正文、标签）
- Data: `Roboto Mono`（时间、登机口、数据）

**Type Scale（8 级）：**
```css
--ts-xs:10px; --ts-sm:12px; --ts-base:14px; --ts-md:16px;
--ts-lg:20px; --ts-xl:28px; --ts-2xl:48px; /* Hero IATA: 96-140px */
```

**色彩：**
```css
--bg:#F8F5EF; --bg-card:#FFFFFF; --bg-warm:#F0EBE2;
--ink:#1A1715; --ink-2:#3A3530; --ink-3:#6E655C; --ink-4:#9E9590;
--gold:#946A10; --gold-b:#E8B82E; --gold-pale:#FDF5DC;
--sage:#3D8B4C; --sage-bg:rgba(61,139,76,0.08);
--amber:#C08D16; --amber-bg:rgba(192,141,22,0.08);
```

**卡片差异化边框（消除 AI Slop #8）：**
- Queue cards: `border-top: 3px solid var(--gold)`
- Budget card: `border-top: 3px solid var(--gold-b)`
- Conclusion detail: `border-bottom: 2px solid var(--gold)`
- Step content: `border-left: 2px solid var(--div)`（灰色，非金色）
- Baggage verdict: `border-left: 4px solid var(--sage)`（绿色，语义正确）
- Offline: 无边框

**双语策略：** 中文主标题（大字 Bebas Neue）+ 英文小标签（小字 Mono uppercase）

**动效清单（全部保留）：**
- IATA 两侧滑入、金色路线描线 + DOH 脉冲
- 步骤数字 slam-in、翻牌队列数字
- 进度条金光 shimmer、分割线从中心扩展
- 胶片横向无限滚动、SVG 路径描画
- 延误徽章脉冲、bon voyage 渐入
- 锚点导航滚动显隐
- 所有动效 prefers-reduced-motion 兼容

---

## 3. 真实 DOH 机场图片

`public/images/doh/` 已下载 10 张：
```
hero-banner.jpg (1.7MB, 1920x1080)  lounges.jpg (124KB)
hotel.jpg (106KB)                    departures.jpg (77KB)
discover.jpg (76KB)                  arrivals.jpg (57KB)
relax.jpg (55KB)                     dine.jpg (51KB)
shop.jpg (48KB)                      services.jpg (28KB)
```

---

## 4. 你的核心任务

**将 `preview-production-cinematic.html` 的设计系统应用到 Next.js 项目（`web/share/`）的全部组件中。**

具体步骤：
1. 读 `preview-production-cinematic.html` 提取完整 CSS 变量和组件样式
2. 重写 `app/globals.css` 和 `tailwind.config.ts`，导入设计系统
3. 重写 8 个卡片组件 + 3 个共享组件，匹配新视觉
4. 更新 `app/plan/[id]/PlanView.tsx` 的布局结构（Queue+Budget 双栏等）
5. 添加 Framer Motion 动效（对应 HTML 中的 CSS 动画）
6. 确保 `pnpm build` 零退出码
7. 生成 DESIGN.md 文档化所有设计 tokens

### 必读文件
- `flyai-transit/docs/API.md` — JSON schema（注意扁平 source_type）
- `preview-production-cinematic.html` — 最终设计参考
- `mocks/plan_doh.json` — Mode A 数据
- `mocks/plan_doh_delay.json` — Mode B 数据
- `types/plan.ts` — TypeScript 类型定义

---

## 5. 设计审查发现的剩余问题（次优先）

上一个 agent 修复了 5 个 🔴 问题，以下 🟡 问题留待你处理：

| # | 问题 | 建议 |
|---|------|------|
| 6 | 部分 section 标题仍居中 | 步骤/排队/行李标题改左对齐 |
| 7 | 交互状态仅作参考展示 | Next.js 中需条件渲染 loading/empty/error |
| 8 | 仅 640px 断点 | 添加 768px 平板断点 |
| 9 | 胶片照片条只用 4 张 | 10 张 DOH 图片全部用上 |
| 10 | 39 处 font-size 仍是硬编码 px | 在 Tailwind 中统一用 type scale tokens |

---

## 6. 验收标准（从原始任务继承）

- [ ] `cd web/share && pnpm install && pnpm build` 零退出码
- [ ] `pnpm dev` 跑起后 `http://localhost:3000/plan/doh-demo` 展示 mock 数据，七张卡片齐全
- [ ] **视觉匹配 `preview-production-cinematic.html`**（Cinematic Widescreen 浅色版）
- [ ] Chrome DevTools responsive 模式下 375px/768px/1280px 三个断点都美观
- [ ] 所有卡片都带 SourceBadge 三态标注（读 `source_type` 扁平字段）
- [ ] 延误卡展示备选航班列表，同航司航班高亮
- [ ] 截图分享按钮能导出 PNG
- [ ] 尊重 `prefers-reduced-motion: reduce`
- [ ] 没有碰 `app/` 或 `cli/` 目录（Python 后端目录）

---

## 7. 不要做

- 不要实现 backend endpoint
- 不要做深色主题（用户明确要浅色）
- 不要跑真实 HTTP 请求（全用 mock JSON fixture）
- 不要删除任何 `preview-*.html` 文件
- 不要修改 `mocks/` 下的 JSON 文件（数据已确认正确）
