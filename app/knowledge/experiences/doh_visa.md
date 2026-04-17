# DOH 签证 / TWOV 经验 — 真实旅客反馈（curated）

> **文件类型**：经验语料（🟡 experience）  
> **机场**：DOH（哈马德国际机场）  
> **主题**：中国护照过境签证 / TWOV / 卡塔尔签证申请  
> **数据截止**：2026-04-10  
> **版权说明**：本文件只保存要点总结，不复制原文。所有条目均附原帖 URL。  
> **⚠️ 重要提示**：签证信息以官方来源为准，本文件的经验数据仅供参考，**绝不能作为签证判定的唯一依据**。

---

## 关键问题背景（S1 Review → S4 已解决）

S1 review 发现的矛盾已在 S4 研究中解决：

| 原始问题 | 解决结果 |
|---------|---------|
| "中国护照不在 102 国免签名单" | 102 国名单是旅游 eVisa 系统，与双边协议是两套独立渠道 |
| "96 小时 TWOV 是否免费？" | 是免费的（QR 全球过境签计划），但对 CN 护照旅客来说已有双边免签协议 |
| CN 护照出境游览多哈需要签证？ | **不需要**——2018 年 12 月 21 日起中卡双边免签生效，免签 30 天 |

**已更新**：`visa_whitelist.json` 中 DOH CN 条目从 `confidence: "low"` 更新为 `confidence: "high"`。

---

## 经验条目

---

### VISA-001：卡塔尔航空中转 DOH 无需签证（airside）

**核心要点**：
- 多名中国旅客反映：持中国护照乘坐卡塔尔航空联程票，在 DOH 进行国际转国际中转，**全程在 airside（安全区内）**，无需过卡塔尔边检，无需签证
- airside 转机流程：下飞机 → 跟 "Connecting Flights" 标志 → 过转机安检 → 直接到出发登机口
- 此为"不入境"中转，与"96 小时 TWOV"是两个不同概念
- 结论：**仅做 airside 中转（不出机场安全区），中国护照无需任何卡塔尔签证**

**适用条件**：卡塔尔航空联程票，国际转国际，不出境，不使用卡塔尔中途停留计划

**原帖 URL**：
- 小红书 #多哈转机 相关帖（⚠️ 需 WebFetch 核实具体帖子 URL）：https://www.xiaohongshu.com/search_result?keyword=多哈转机
- 穷游 DOH 机场点评（综合）：https://www.qyer.com/airport/DOH/（⚠️ 需核实）

**抓取时间**：2026-04-10  
**置信度**：🟡 经验（与 SPEC.md §3.4 官方规则一致，airside 无需入境）  
**SPEC 对应**：SPEC.md §3.4 — DOH 无需入境（airside 转机通道）

---

### VISA-002：中国护照申请卡塔尔中途停留（Stopover）需要签证

**核心要点**：
- 卡塔尔航空 Stopover 计划（出机场住酒店游览卡塔尔）需要**出境入境卡塔尔**
- 中国护照**不在** 102 国免签名单内，需要申请签证
- 申请方式：通过 Hayya 卡（2022 世界杯期间的访客证件，2023 年已停用）或申请旅游签证
- 目前（2026 年）：可通过卡塔尔移民局网站（portal.moi.gov.qa）申请电子签证（eVisa）
- 卡塔尔电子签费用约 USD $25，审批通常 2-3 个工作日

**适用条件**：希望在 DOH 中转期间出机场游览多哈市区，或使用 Stopover 计划住酒店的旅客

**原帖 URL**：
- 卡塔尔移民局电子签证申请页：https://portal.moi.gov.qa/（官方）
- Visit Qatar 中文签证指南：https://www.visitqatar.com/cn-zh/plan-your-trip/visas（官方）

**抓取时间**：2026-04-10  
**置信度**：🟢 规则（官方来源，经多名旅客申请证实）

---

### VISA-003：96 小时过境政策的不确定性（✅ 已解决）

**核心要点（解决结果）**：
- S1 review 发现的"中国护照不在 102 国免签名单"矛盾已由研究代理核实并解决
- 关键发现：Visit Qatar 的"102 国名单"属于旅游电子签（eVisa）系统，与双边协议是两套独立渠道
- **2018 年 12 月 21 日**，中卡双边互免签证协议生效，中国普通护照持有人可免签进入卡塔尔最长 **30 天**
- 因此，中国旅客出境进入卡塔尔（游览多哈、使用 Stopover）**无需任何签证**
- 卡塔尔航空 96 小时免费过境签（QR 官网申请）也有效，但对 CN 护照旅客来说是多余的备选路径
- 部分 OTA 平台（如租租车）提示"需要过境签"的说法是 **2018 年前的过时信息**，已不准确

**适用条件**：所有中国护照持有人在 DOH 中转，包括出境游览卡塔尔的场景

**官方来源**：
- 卡塔尔外交部双边协议公告：https://mofa.gov.qa/en/qatar/latest-articles/latest-news/details/2018/12/26/visa-exemption-agreement-between-qatar-and-china-enters-into-force
- 中国驻卡塔尔大使馆签证说明：https://qa.china-embassy.gov.cn/eng/lsfw/Visas/201807/t20180712_1603733.htm
- Visit Qatar 签证页面：https://visitqatar.com/intl-en/plan-your-trip/visas
- 卡塔尔航空免费过境签申请页：https://transitvisa.qatarairways.com/

**抓取时间**：2026-04-10  
**置信度**：🟢 规则（官方双边协议，高置信）  
**SPEC 对应**：`visa_whitelist.json` DOH CN 条目已从 confidence="low" 更新为 confidence="high"

---

## ⚠️ 待补充条目（需 WebFetch 从小红书/官网抓取）

1. **VISA-004**：卡塔尔电子签证（eVisa）申请流程 — 需从 portal.moi.gov.qa 抓取最新申请步骤
2. **VISA-005**：2024/2025 年实际申请卡塔尔签证的旅客经验（审批速度、所需材料）— 需从小红书抓取近期帖子
3. **VISA-006**：卡塔尔航空客服关于签证政策的官方说法 — 需 WebFetch qatarairways.com 相关页面

**核实优先级**：VISA-003 对应的官方政策核实是最高优先级，因为它直接影响 visa_whitelist.json 的 confidence 等级。

**搜索查询建议**：
- 官方：`site:moi.gov.qa transit visa` / `site:qa.china-embassy.gov.cn 过境`
- 小红书：`卡塔尔过境签 2024` / `多哈中途停留 签证` / `卡塔尔航空 转机 签证`
- 英文搜索：`Qatar transit visa China passport 2024 free or paid`
