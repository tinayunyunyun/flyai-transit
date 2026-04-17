# S4 — DOH 知识 curate（硬规则 + 经验语料）

## 1. 项目背景
`flyai-transit` 的知识库 curate 工作。DOH 多哈哈马德国际机场是 Phase 1 的"极致机场"，需要深度知识（硬规则 + 经验语料）。其他 4 个机场（NRT/ICN/HKG/SIN）只需基础版。
- 技术栈：Markdown + JSON，不写代码
- 仓库根目录：`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`
- 关键目录：`app/knowledge/airports/` 和 `app/knowledge/experiences/`
- **必须先读的文件**：
  - `flyai-transit/docs/SPEC.md` — 业务规则规范（全中文）
  - `flyai-transit/app/models.py` — 数据结构（curated 数据要能对应 models 中的字段）

## 2. S1 Review 后的关键变更和重要发现

### ⚠️ 签证信息必须重点验证

S1 review 期间从 Visit Qatar 官网（visitqatar.com/cn-zh）发现了关键矛盾：

| SPEC.md 当前写的 | Visit Qatar 官网说的 |
|-----------------|-------------------|
| "96 小时过境免签（TWOV）" | 中国护照**不在 102 国免签名单内** |
| 暗示免费免签 | "96 小时"可能是**付费过境签**，非免费 TWOV |

**你必须做的**：
1. 交叉验证卡塔尔内政部官网（moi.gov.qa）和中国驻卡塔尔大使馆的最新政策
2. 明确区分："免签入境"vs"过境免签(TWOV)"vs"付费过境签"——三者是不同的东西
3. 如果无法确认，visa_whitelist.json 中该条目的 confidence 设为 "low"，conditions 写明所有不确定点

### DOH 机场官方数据（S1 已搜到）

以下数据已在 S1 搜索验证，直接可用于 doh.md：

**步行时间矩阵**（来源：dohahamadairport.com/transfers）：
- 同侧 concourse（A↔B 或 D↔E）：3-6 分钟
- 中间连接（C↔任意）：2-8 分钟
- 跨侧（A/B ↔ D/E）：10-14 分钟

**旅客捷运列车（Automated People Mover）**：
- Doppelmayr 缆索驱动，南站（A/B 侧）↔ 北站（D/E 侧），约 500 米
- 单程 90 秒，站台停留 44 秒，24 小时双车对开
- 吞吐量 6300 人/小时/方向，基本无需等候
- 来源：Wikipedia + Gulf Times + 机场官方新闻稿

**Concourse 结构**：A/B 南侧，D/E 北侧，C 中间。2025 年 D/E 扩建完成。
- Concourse A：10 个登机口（2 个 A380）
- Concourse B：10 个登机口（2 个 A380）
- Concourse C：24 个 + 44 个远机位（2 个 A380）
- Concourse D：2025 年 3 月扩建启用
- Concourse E：2025 年 2 月启用，51,000 平方米，8 个近机位

**免费设施**：
- 免费 WiFi 全航站楼覆盖
- 免费安静休息室（Quiet Room）：Concourse A/B/C/D 都有，男/女/家庭分区，躺椅
- The ORCHARD 热带花园：300 棵树 + 25,000 丛灌木，免费开放
- 儿童游乐区（Play Area）

**付费设施**：
- Sleep 'n Fly 睡眠舱：北站 Concourse C（C30/C31 对面，有淋浴）+ 南站 Concourse B（灯熊旁，无淋浴），~$76/2h 起
- Be Relax 淋浴 & Spa
- Vitality 健身中心（25m 泳池、健身房、壁球）
- Oryx Airport Hotel（airside，不需出境）
- 预订：+974 5054 0869 / reservations.doh@airport-sleepover.com

**中途停留计划**（Visit Qatar）：
- 通过卡塔尔航空预订，酒店每人每晚 $14 起，最长 4 晚
- 含 4/5 星酒店 + 早餐
- 需要签证（中国旅客需办过境签或旅游签）

**行李追踪补充**：
- WorldTracer（SITA/IATA 丢失行李追踪系统）无免费 API
- 但应在离线信息包中告知旅客：如行李未到，去行李服务柜台报失获取 WorldTracer 参考号，可在 trackmybag.aero 追踪

## 3. 你的任务
1. 写 `app/knowledge/airports/doh.md`（DOH 深度版）
2. 写 `app/knowledge/airports/{nrt,icn,hkg,sin}.md`（其他四机场基础版）
3. 写 `app/knowledge/visa_whitelist.json`（DOH 签证 + 其他四机场基础规则）
4. 写经验语料文件（从小红书/博客 WebSearch + WebFetch curated）
5. 写 `flyai-transit/docs/CONTENT_PIPELINE.md`

## 4. 不要做（anti-goals）
- 不要在签证白名单里写任何没有官方 URL 支持的条款（宁可留空）
- 不要从小红书复制长段落（版权风险），只提取"要点总结 + 原帖链接"
- 不要写 Python 代码
- 不要改 `app/models.py` 或其他 core 模块
- 不要 curate 除这 5 个机场外的其他机场

## 5. 输入 / 输出契约
**输入**：
- `flyai-transit/docs/SPEC.md`（规则规范）
- `flyai-transit/app/models.py`（数据结构）
- 用 WebSearch/WebFetch 抓取：卡塔尔内政部官网、卡塔尔航空官网 transit 页、Visit Qatar 签证页（visitqatar.com/cn-zh/plan-your-trip/visas）、ifly.com/airport/DOH、小红书"多哈 中转"相关公开页
- 以上 S1 已搜到的 DOH 官方数据

**输出文件**：
- `flyai-transit/app/knowledge/airports/doh.md` — 深度版，至少覆盖：concourse 结构（含 2025 D/E 扩建）、步行时间矩阵（官方数据）、旅客捷运详情、MCT、过境签证/TWOV（交叉验证后）、卡塔尔航空联程行李、常见走错点、免费设施（Quiet Room + ORCHARD + WiFi）、付费设施（Sleep 'n Fly 精确位置 + Oryx Hotel）、行李丢失后怎么办（WorldTracer）
- `flyai-transit/app/knowledge/airports/nrt.md` — 基础版，100-150 行
- `flyai-transit/app/knowledge/airports/icn.md`
- `flyai-transit/app/knowledge/airports/hkg.md`
- `flyai-transit/app/knowledge/airports/sin.md`
- `flyai-transit/app/knowledge/visa_whitelist.json` — DOH 详细（⚠️ 必须交叉验证） + 其他 4 机场简版
- `flyai-transit/app/knowledge/experiences/doh_baggage.md`
- `flyai-transit/app/knowledge/experiences/doh_visa.md`
- `flyai-transit/app/knowledge/experiences/doh_transfer_flow.md`
- `flyai-transit/docs/CONTENT_PIPELINE.md` — curated 流程和审校 routine

## 6. 验收标准
- [ ] `visa_whitelist.json` 通过 `python -c "import json; json.load(open('app/knowledge/visa_whitelist.json'))"` 零退出码
- [ ] DOH 的签证白名单条目必须包含至少两个独立官方来源 URL
- [ ] DOH 签证条目如果无法确认"免费 TWOV"vs"付费过境签"，confidence 必须设为 "low" 并在 conditions 中写明
- [ ] 所有 experiences/*.md 的每条经验都有原帖 URL + 抓取时间
- [ ] `doh.md` 至少覆盖：concourse 结构（含 D/E 扩建）、官方步行时间矩阵、旅客捷运详情、MCT、签证、行李、常见走错点、免费设施（Quiet Room/ORCHARD/WiFi）、付费设施（Sleep 'n Fly 北站 C30 旁/南站灯熊旁）、行李丢失指引
- [ ] 没有写代码，没有改 `app/core/` 或 `app/fetchers/`
- [ ] ⚠️ **交付后请用户人工 review visa_whitelist.json 再签收**
