# S5 — Web 前端分享页 + Framer Motion 动效

## 1. 项目背景
`flyai-transit` 的 C 端分享页。用户点开 `/plan/{id}` 看到 7 张卡片（结论/分步动线/航站楼地图/排队/时间预算/行李/离线信息）+ 可选延误卡，浅色响应式，Framer Motion 酷炫动效。
- 技术栈：Next.js 14 + TypeScript + Tailwind CSS + Framer Motion + html2canvas（截图）
- 仓库根目录：`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`
- 关键目录：`web/share/` 是你的唯一工作目录
- **必须先读的文件**：
  - `flyai-transit/docs/API.md` — JSON schema（注意所有模型都是扁平 source_type，不是嵌套 source 对象）
  - `/Users/yunzhi/.claude/plans/mossy-drifting-lecun.md` 第 6 节 — 视觉方向

## 2. S1 Review 后的关键变更（你必须知道的）

1. **所有模型用扁平 source_type 字段**：JSON 里是 `"source_type": "rule"` 而不是 `"source": {"source_type": "rule"}`。SourceBadge 组件直接读顶层 source_type 即可

2. **行李判断三级不是四级**：BaggageCard 中的判断级别只有 1/2/3

3. **DelayPlan 新增 alternative_flights**：延误应急卡需要展示备选航班列表，每个备选航班含 flight_iata / airline_name / scheduled_departure / same_airline / rebooking_note

4. **时间压力动态阈值**：TimeBudgetCard 中的进度条参考值现在是 MCT 的倍数（有 MCT 时），不是固定 45/90 分钟

## 3. 你的任务
实现 `web/share/` 下完整的 Next.js 应用。开发期用 mock JSON 数据（从 API.md 的示例），不真的调 backend。

### 卡片结构（7+1 张）
| 卡片 | 组件 | 关键动效 |
|------|------|---------|
| 结论卡 | `ConclusionCard.tsx` | stagger fade-up 入场 + 时间压力标签呼吸脉冲 |
| 分步动线卡 | `StepFlowCard.tsx` | 路径虚线绘制动画（从步骤 1 描画到 N） |
| 航站楼地图卡 | `AirportMapCard.tsx` | SVG 路径 draw 动画 + 地图 parallax |
| 排队情况卡 | `QueueCard.tsx` | 数字跳动动画（count-up） |
| 时间预算卡 | `TimeBudgetCard.tsx` | 水平进度条填充动画 |
| 行李重托运卡 | `BaggageCard.tsx` | 卡片翻转展开"如何看小票"折叠区 |
| 离线信息卡 | `OfflinePackCard.tsx` | 悬停微抬 + 点击一键复制 |
| 延误应急卡（Mode B） | `DelayEmergencyCard.tsx` | 红色脉冲 + 倒计时 + **备选航班列表** |

### 通用组件
- `SourceBadge.tsx` — 三态徽章：🟢 规则 / 🟡 经验 / ⚪ 未知（读 `source_type` 扁平字段）
- `ShareButton.tsx` — html2canvas 截图分享
- `AlternativeFlightList.tsx` — 备选航班列表组件（同航司高亮）

## 4. 不要做（anti-goals）
- 不要实现 backend endpoint（S2/S3/S6 的事）
- 不要深色主题（用户已明确要浅色）
- 不要做营销页/落地页（只做 `/plan/{id}` 分享页）
- 不要过度动效（每张卡最多 1-2 个主动效，尊重 prefers-reduced-motion）
- 不要跑真实 HTTP 请求（全用 mock JSON fixture）

## 5. 输入 / 输出契约
**输入**：
- `flyai-transit/docs/API.md` — JSON schema（⚠️ 注意扁平 source_type 格式）
- `/Users/yunzhi/.claude/plans/mossy-drifting-lecun.md` 第 6 节 — 视觉方向

**输出文件**：
- `flyai-transit/web/share/package.json`
- `flyai-transit/web/share/next.config.js`
- `flyai-transit/web/share/tailwind.config.ts`
- `flyai-transit/web/share/app/plan/[id]/page.tsx` — 主页面
- `flyai-transit/web/share/components/cards/` — 8 个卡片组件
- `flyai-transit/web/share/components/SourceBadge.tsx`
- `flyai-transit/web/share/components/ShareButton.tsx`
- `flyai-transit/web/share/components/AlternativeFlightList.tsx`
- `flyai-transit/web/share/mocks/plan_doh.json` — Mode A 示例（使用 API.md 中的 TransitPlan 示例）
- `flyai-transit/web/share/mocks/plan_doh_delay.json` — Mode B 示例（含 alternative_flights）
- `flyai-transit/web/share/README.md`

## 6. 验收标准
- [ ] `cd web/share && pnpm install && pnpm build` 零退出码
- [ ] `pnpm dev` 跑起后访问 `http://localhost:3000/plan/doh-demo` 展示 mock 数据，七张卡片齐全，动效流畅
- [ ] Chrome DevTools responsive 模式下 375px/768px/1280px 三个断点都美观
- [ ] 所有卡片都带 SourceBadge 三态标注（直接读 `source_type` 扁平字段）
- [ ] 延误卡展示备选航班列表，同航司航班高亮
- [ ] 截图分享按钮能导出 PNG
- [ ] 尊重 `prefers-reduced-motion: reduce`（动效退化为 fade）
- [ ] 没有碰 `app/` 或 `cli/` 目录
