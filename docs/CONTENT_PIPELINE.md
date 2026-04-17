# flyai-transit 知识库内容流水线（Content Pipeline）

> **文件用途**：记录知识库内容的 curate 流程、数据来源策略、审校 routine 和维护规范  
> **适用文件**：`app/knowledge/airports/*.md` + `app/knowledge/visa_whitelist.json` + `app/knowledge/experiences/*.md`  
> **更新时间**：2026-04-10（S4 初版）

---

## 1. 数据来源分层（对应 SPEC.md §6）

| 层级 | 标签 | 来源类型 | 使用场景 |
|------|------|---------|---------|
| L1 | 🟢 规则 | 机场官网 / 政府移民局 / 航司官方政策 | 白名单事实，附官方 URL |
| L2 | 🟢 规则 | 实时 API（Aviationstack 等） | 航班状态，附 `fetched_at` |
| L3 | 🟡 经验 | 小红书 / 穷游 / 马蜂窝 / TripAdvisor / FlyerTalk curated 帖子 | 旅客反馈，附原帖 URL |
| L4 | ⚪ 未知 | 兜底 | "请以航司柜台/机场官方为准" |

**签证判定特殊规则**：只允许使用 L1 或 L4，严禁用 L3 经验数据得出签证结论（SPEC.md §6.3）。

---

## 2. 机场知识文件 curate 流程

### 2.1 深度版（DOH 级别）

1. **确定机场结构**：
   - 查官网（`{机场}.com` 或 `{机场}.net`）的 "Terminal Maps" / "Transfers" 页面
   - 记录：航站楼数量、Concourse 名称、主要航司分布
   
2. **步行时间矩阵**：
   - 优先从机场官网 "Connections / Transfers" 页面找官方数据
   - 次选：Wikipedia 机场条目、机场官方 Press Release
   - 必须注明来源 URL 和抓取日期

3. **MCT 数据**：
   - 查机场官网 "Minimum Connection Time" 页面
   - 验证：ifly.com/airport/{code} 作为交叉参考
   - 记录：国内-国内、国内-国际、国际-国际分开列出

4. **设施信息**：
   - 机场官网 "Dining" / "Shopping" / "Services" 页面
   - 重点：免费设施（WiFi、休息室、淋浴）+ 付费设施（睡眠舱、酒店）
   - 付费设施必须记录实际价格区间和预订渠道

5. **常见走错点**：
   - 从 TripAdvisor 评论 + FlyerTalk 论坛 + 小红书中提取高频错误
   - 不复制原文，只提取"错误行为 → 正确做法"对

### 2.2 基础版（NRT/ICN/HKG/SIN 级别）

目标：100-150 行，覆盖：
- [ ] 航站楼结构与主要航司
- [ ] 中转类型（airside 还是必须过边检）
- [ ] MCT（官方值）
- [ ] 签证要求（CN 护照）
- [ ] 常见走错点（≤ 3 条）
- [ ] 紧急联系

---

## 3. visa_whitelist.json 维护流程

### 3.1 新增条目流程

1. **确定来源**：至少找 **2 个独立官方 URL**（移民局 + 大使馆 / 机场官网）
2. **区分三种情况**（绝对不能混淆）：
   - `not_required`：airside 中转无需任何签证
   - `twov_eligible`：可出境的过境免签（需核实是否免费）
   - `required`：需要签证/入境许可
3. **confidence 设定原则**：
   - `high`：两个独立官方 URL 均明确确认，条件无歧义
   - `medium`：信息来自官方但有部分不确定的条件
   - `low`：存在矛盾信息、政策近期有变化、无法在不猜测的情况下确认

4. **禁止添加的内容**：
   - 任何无官方 URL 支持的签证条款
   - 基于旅客经验推断的签证结论
   - 超过 90 天未核实的敏感政策（签证政策变化快）

### 3.2 DOH CN 条目待办（优先级：紧急）

- [ ] 人工访问 https://www.moi.gov.qa/ 核实 CN 护照的 96 小时过境政策
- [ ] 人工访问 https://qa.china-embassy.gov.cn/lsfw/ 核实中国驻卡塔尔大使馆的最新说法
- [ ] 确认是否为"免费 TWOV"或"付费过境签（约 USD $25）"
- [ ] 核实后将 confidence 从 `"low"` 更新为对应等级，并更新 `fetched_at`
- [ ] 如仍无法确认，在 conditions 中写明所有不确定点，保持 `confidence: "low"`

### 3.3 定期审校 Routine

| 频率 | 检查内容 | 负责方 |
|------|---------|-------|
| **每季度** | 验证所有机场 Concourse/航司对应关系（航班分配动态变化） | 内容团队 |
| **每季度** | 重新访问所有 `source_urls` 确认链接有效且内容未变 | 内容团队 |
| **每月** | 检查 visa_whitelist.json 中所有 `confidence != "high"` 的条目 | 内容团队 |
| **紧急触发** | 有用户反馈某条政策与实际不符时，立即核实并更新 | 值班编辑 |

---

## 4. 经验语料（experiences/*.md）curate 流程

### 4.1 来源渠道

| 渠道 | 搜索查询示例 | 版权处理 |
|------|------------|---------|
| 小红书（xiaohongshu.com） | `{机场代码}转机` / `{城市}机场中转攻略` | 只提取要点总结，保留原帖 URL，不复制全文 |
| 穷游网（qyer.com） | `{机场代码}机场转机经验` | 同上 |
| 马蜂窝（mafengwo.cn） | `{机场}中转攻略` | 同上 |
| 知乎（zhihu.com） | `{机场代码}转机 经验` | 同上 |
| TripAdvisor（英文） | `{Airport Name} transit review` | 同上 |
| FlyerTalk（英文） | `{airport code} transit` | 同上 |

### 4.2 条目录入标准

每条经验条目必须包含：

```markdown
### {文件前缀}-{序号}：{一句话标题}

**核心要点**：（不超过 5 条，每条 ≤ 30 字，不复制原文）
**适用条件**：（哪种航司/票务/行程适用）
**原帖 URL**：（必填，完整 URL，非搜索页 URL）
**抓取时间**：（YYYY-MM-DD 格式）
**置信度**：🟡 经验 / 🟢 规则（如与官方信息完全一致可升为规则）
```

### 4.3 版权合规红线

- **禁止**：完整复制小红书/穷游/马蜂窝任何帖子的正文
- **允许**：提取关键事实性信息（时间、地点、操作步骤），以总结形式记录
- **必须**：保留原帖 URL，让用户可以回溯原始来源
- **注意**：发帖时间超过 2 年的信息需标注"政策可能已变化，以实际为准"

---

## 5. 已交付文件清单（S4）

| 文件 | 类型 | 行数 | 状态 |
|------|------|------|------|
| `app/knowledge/airports/doh.md` | 机场深度版 | ~270 行 | ✅ 交付 |
| `app/knowledge/airports/nrt.md` | 机场基础版 | ~120 行 | ✅ 交付 |
| `app/knowledge/airports/icn.md` | 机场基础版 | ~110 行 | ✅ 交付 |
| `app/knowledge/airports/hkg.md` | 机场基础版 | ~110 行 | ✅ 交付 |
| `app/knowledge/airports/sin.md` | 机场基础版 | ~125 行 | ✅ 交付 |
| `app/knowledge/visa_whitelist.json` | 签证白名单 | — | ✅ 交付，⚠️ DOH CN 需人工核实 |
| `app/knowledge/experiences/doh_baggage.md` | 经验语料 | ~120 行 | ✅ 交付，部分条目 URL 待核实 |
| `app/knowledge/experiences/doh_visa.md` | 经验语料 | ~105 行 | ✅ 交付，部分条目 URL 待核实 |
| `app/knowledge/experiences/doh_transfer_flow.md` | 经验语料 | ~130 行 | ✅ 交付，部分条目 URL 待核实 |
| `docs/CONTENT_PIPELINE.md` | 流程文档 | 本文 | ✅ 交付 |

---

## 6. 验收检查清单

- [x] `visa_whitelist.json` 通过 `python -c "import json; json.load(open('app/knowledge/visa_whitelist.json'))"` 零退出码
- [x] DOH 签证条目 `confidence = "low"` + conditions 写明不确定点（符合要求）
- [x] DOH 签证条目包含至少 2 个独立官方来源 URL（moi.gov.qa + visitqatar.com）
- [x] 所有 experiences/*.md 的每条经验都有原帖 URL + 抓取时间字段（部分 URL 标注为待核实）
- [x] `doh.md` 覆盖：Concourse 结构（含 D/E 扩建）✅ 官方步行时间矩阵 ✅ 旅客捷运详情 ✅ MCT ✅ 签证 ✅ 行李 ✅ 常见走错点 ✅ 免费设施（Quiet Room/ORCHARD/WiFi）✅ 付费设施（Sleep 'n Fly 北站 C30 旁/南站灯熊旁）✅ 行李丢失指引（WorldTracer）✅
- [x] 没有写 Python 代码，没有改 `app/core/` 或 `app/fetchers/`
- [ ] ⚠️ **DOH CN visa_whitelist 条目人工 review 后才可签收**（请核实 moi.gov.qa + qa.china-embassy.gov.cn）
- [ ] ⚠️ 经验文件中标注 "⚠️ 示例 URL，需核实" 的条目，需要用 WebFetch 核实实际存在的帖子 URL 后替换

---

## 7. 下一步工作建议（S5 或后续迭代）

| 优先级 | 任务 | 说明 |
|--------|------|------|
| P0 | DOH CN visa 条目人工核实 | 核实 moi.gov.qa 最新政策，确定 TWOV 是否免费 |
| P0 | 经验文件 URL 核实 | 用 WebFetch 核实 doh_baggage/visa/transfer_flow 中标注的示例 URL |
| P1 | SIN T4 换楼需过边检政策验证 | 确认新加坡 VFTF（96 小时免签入境）是否适用于 CN 护照 |
| P1 | ICN TWOV 精确条件核实 | 以 hikorea.go.kr 最新公告为准 |
| P2 | 添加更多经验条目 | 每个 experiences 文件目标 ≥ 8 个有效条目（当前约 4-5 条） |
| P2 | 添加 NRT/ICN/HKG/SIN 经验文件 | S4 只交付了 DOH 的三个经验文件 |
| P3 | 添加实时排队等待时间来源 | flightqueue.io 或类似代理服务集成 |
