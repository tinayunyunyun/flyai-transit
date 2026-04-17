---
name: transit-navigator
display_name: "FlyAI Transit — 国际中转智能助手 / International Transit Navigator"
description: >
  国际机场中转智能导航助手。通过 flyai-transit CLI 帮助旅客规划转机方案、评估延误影响、
  判断行李是否直挂。支持触发词：转机、中转、过境、换乘、layover、transit、connecting flight、
  transfer、行李直挂、行李重托、机场等候。
  International airport transit navigator. Generates transit plans, delay emergency assessments,
  and baggage re-check judgments via the flyai-transit CLI.
metadata:
  version: 1.0.0
  agent:
    type: tool
    runtime: python
  intents:
    - transit_planning
    - layover_guidance
    - delay_emergency
    - baggage_recheck
  patterns:
    - "(转机|中转|过境|换乘).*(方案|攻略|指引|多久|来不来得及)"
    - "(layover|transit|transfer|connecting flight).*(plan|guide|how long|enough time)"
    - "(行李|luggage|baggage).*(直挂|重托|recheck|through-check)"
    - "(延误|delay).*(赶得上|来得及|换乘|转机|可以|impossible|make it)"
    - "(DOH|多哈|哈马德|卡塔尔).*(转机|中转)"
    - "(航班延误|flight delayed).*(转机|connection|still make)"
    - "(passport|护照|签证|visa).*(转机|transit|过境)"
---

# flyai-transit CLI 调用指南

**此 Skill 只做一件事：调用 `flyai-transit` CLI，获取结构化 JSON，然后向用户解读。**

---

## 前置条件

```bash
# 确认 CLI 已安装
flyai-transit --version

# 确认 fixture 模式开启（开发/演示不消耗真实 API 配额）
export AVIATIONSTACK_USE_FIXTURE=1
```

---

## 命令一：生成完整转机方案（Mode A）

```bash
flyai-transit plan \
  --in <入境航班>  \
  --out <出境航班> \
  --via <中转机场> \
  [--date YYYY-MM-DD] \
  [--nationality CN] \
  [--baggage-tag-dest <终点三字码>] \
  [--separate-ticket]
```

**示例：**
```bash
flyai-transit plan --in QR123 --out QR570 --via DOH --nationality CN
```

**关键输出字段：**
- `plan_id` + `share_url` — 24 小时有效分享链接
- `time_pressure` — relaxed / normal / tight
- `mct.mct_minutes` / `mct.buffer_minutes` — 最小中转时间 / 缓冲时间
- `immigration.required` — 是否需要过边检
- `baggage_decision.verdict` — likely_through / recheck_required / unknown
- `visa_check.verdict` — twov_eligible / not_required / required / unknown
- `steps[]` — 分步转机指引

---

## 命令二：延误应急评估（Mode B）

```bash
flyai-transit delay \
  --in <入境航班> \
  --out <出境航班> \
  --via <中转机场> \
  --delay <延误分钟数>
```

**示例：**
```bash
flyai-transit delay --in QR123 --out QR570 --via DOH --delay 45
```

**关键输出字段：**
- `verdict` — can_make_it / unlikely / impossible
- `remaining_transit_minutes` — 延误后剩余中转时间
- `actual_need_minutes` — 实际需要的最少时间
- `rush_steps[]` — 紧急赶机步骤
- `alternative_flights[]` — 备选航班（verdict ≠ can_make_it 时）
- `live_position` — 航机实时位置（active 状态时）

---

## 命令三：行李直挂判断

```bash
flyai-transit baggage \
  --in <入境航班> \
  --out <出境航班> \
  --via <中转机场> \
  [--tag-dest <行李小票终点>] \
  [--separate-ticket]
```

**示例：**
```bash
flyai-transit baggage --in QR123 --out LH456 --via DOH --tag-dest LHR
```

---

## 解读规则

拿到 JSON 后，按以下规则向用户解释：

1. **source_type = "rule"** → 🟢 官方规则，可信度高
2. **source_type = "experience"** → 🟡 真实旅客经验，供参考
3. **source_type = "unknown"** → ⚪ 未知，请以官方为准

**签证结论**：
- 永远带上 `visa_check.disclaimer` 免责声明
- 不允许说"肯定可以过境免签"——只能说条件和来源

**行李直挂**：
- 始终告知 `how_to_confirm`（查看行李小票三字码）

**share_url**：
- 在回答末尾提供分享链接，方便用户截图

---

## 参考数据

机场注册表（含各机场官方地图、MCT、官方链接）位于：
`references/airport_registry.json`

DOH 重点机场深度知识位于：
`app/knowledge/airports/doh.md`（555 行，含步行矩阵、Concourse 布局、过境免签条件等）
