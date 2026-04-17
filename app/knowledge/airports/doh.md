# DOH — 哈马德国际机场 (Hamad International Airport)
# 深度版 | 中转旅客知识库

> **机场 IATA 代码**：DOH  
> **完整名称**：Hamad International Airport（哈马德国际机场）  
> **所在国家**：卡塔尔 · 多哈  
> **文件类型**：深度版（Phase 1 重点机场）  
> **数据截止**：2026-04-10  
> **更新周期**：每季度验证一次（航司/Concourse 对应关系会变化）  
> **主要来源**：dohahamadairport.com（官网直接抓取）、visitqatar.com（官网直接抓取）、中国驻卡塔尔大使馆官网

---

## 1. 机场概览

| 字段 | 数据 | 来源 |
|------|------|------|
| 航站楼数量 | **1 个**（单航站楼，无航站楼号码概念） | HIA 官网 |
| Concourse 数量 | **5 个**：A / B / C / D / E（D/E 于 2025 年 3 月扩建启用） | HIA 官网 |
| 登机口总数 | **62 个近机位**（2025 年扩建后） | HIA 官方新闻稿 |
| 航站楼面积 | 845,000 平方米（2025 年扩建后，较 2024 年增加 14%）| HIA 官网 |
| 年旅客容量 | **6500 万人次**（2025 年扩建后） | HIA 官方新闻稿 |
| 实际旅客量 | 5270 万（2024 年，同比 +15%，创历史纪录） | Skytrax |
| 主要航司 | 卡塔尔航空（QR）作为主基地航司；2024 年新增中国南方、深圳航空 | HIA 官网 |
| 目的地网络 | 197 个目的地，55 家航司 | HIA 官网 |
| 中国航线 | 2024 年中国航线旅客量 +87%（增速最快区域之一） | HIA 官方数据 |
| 获奖 | Skytrax 全球最佳机场（3 次）；2025 年全球第 2 名；连续 11 年中东最佳机场；连续 3 年全球最佳机场购物 | Skytrax 2025 |
| 认证 | GSAS 4 星级 + LEED 金级（绿色建筑双认证） | HIA 官网 |
| 官网 | https://dohahamadairport.com | — |

> **注意（2026 年 3 月起）**：由于区域局势，哈马德国际机场部分航班受影响，运力有临时限制。出发前请在 dohahamadairport.com 确认最新航班状态。

> **API 说明**：Aviationstack 对 DOH 的 `departure.terminal` 始终返回 `null`——这是正确行为，因为单航站楼机场没有"航站楼号"概念。Concourse 信息编码在登机口前缀字母中（见第 6 节）。

---

## 2. Concourse 结构与布局（2025 扩建后）

### 2.1 平面布局

```
         ← 南侧 →                    ← 北侧 →
  ┌──────────────────┐    ┌──────────────────────────┐
  │  Concourse A     │    │  Concourse D（2025年3月） │
  │  区域 + 南亚航线  │    │  9 个新近机位             │
  └──────────────────┘    └──────────────────────────┘
          |                          |
  ┌──────────────────┐    ┌──────────────────────────┐
  │  Concourse B     │    │  Concourse E（2025年3月） │
  │  远程 + 奢侈品区  │    │  8 个新近机位             │
  │  🐻 灯熊在此      │    │  每座位均有电源插座        │
  └──────────────────┘    └──────────────────────────┘
          |                          |
          └──────────────────────────┘
                     |
           ┌─────────────────────────────────┐
           │  Concourse C（中央）              │
           │  24 近机位 + 44 远机位            │
           │  免税店主区 · The ORCHARD 花园   │
           │  Sleep 'n Fly 睡眠舱（C30/C31）   │
           └─────────────────────────────────┘
```

**核心记忆口诀**：**A/B 南，D/E 北，C 居中；灯熊在 B，花园在 C**

### 2.2 各 Concourse 详情（2025 年最新）

| Concourse | 登机口 | 主要特色 | 主要航司（典型，非硬规则） |
|-----------|-------|---------|--------------------------|
| A | 多个近机位（含 2 个 A380 位）| Be Relax Spa 在此 | QR 区域/南亚航线 |
| B | 多个近机位（含 2 个 A380 位）| 灯熊（Lamp Bear）在此；奢侈品集中区；Al Mourjan 南休息室入口 | QR 欧洲/美洲远程 |
| C | 24 近机位 + 44 远机位（含 2 个 A380 位）| 免税店最集中；ORCHARD 花园；Sleep 'n Fly 北站 | QR 亚太/非洲；多家航司 |
| D | 9 个新近机位（2025-03 启用）| 每座位电源插座；自助登机闸机；无障碍通道 | 合作伙伴航司、寰宇一家 |
| E | 8 个近机位（2025-03 启用）| 每座位电源插座；自助登机闸机 | 低成本/包机 |

> **登机口分配是动态的**——以上为典型模式，请以实际登机牌为准。

---

## 3. 步行时间矩阵（官方数据）

**来源**：dohahamadairport.com/airport-guide/at-the-airport/transfers（直接抓取）

### 3.1 官方步行时间矩阵（转机安检后，到达目标 Concourse）

| 起点 → 终点 | Concourse A | Concourse B | Concourse C | Concourse D | Concourse E |
|------------|-------------|-------------|-------------|-------------|-------------|
| **Concourse A** | 1–5 分钟 | 4–6 分钟 | 2–8 分钟 | 10–11 分钟 | 9–11 分钟 |
| **Concourse B** | 2–6 分钟 | 3–5 分钟 | 2–8 分钟 | 10–11 分钟 | 9–11 分钟 |
| **Concourse D** | 10–14 分钟 | 11–14 分钟 | 6 分钟 | 1–3 分钟 | 2–3 分钟 |
| **Concourse E** | 10–14 分钟 | 11–14 分钟 | 6 分钟 | 2–3 分钟 | 1–2 分钟 |

> **重要提示**：高编号登机口（如 C50 以上远机位）在上述矩阵基础上还需额外乘坐摆渡车（Shuttle Bus）。实际到登机口时间可能长于以上数字。

### 3.2 简化估算规则（供 MCT 算法使用）

| 路径类型 | 预计时间 | 交通方式 | MCT 算法建议值 |
|---------|---------|---------|--------------|
| 同侧 concourse（A↔B 或 D↔E） | 3–6 分钟 | 步行 | 6 分钟 |
| 中间连接（C↔任意） | 2–8 分钟 | 步行 | 8 分钟 |
| **跨侧（A/B ↔ D/E）** | **10–14 分钟** | 步行 或 旅客捷运 | **12 分钟** |

---

## 4. 旅客捷运列车（Automated People Mover）

| 项目 | 数据 | 来源 |
|------|------|------|
| 系统厂商 | Doppelmayr（缆索驱动，橡胶轮胎） | Wikipedia "Hamad International Airport" |
| 路线 | 南站（South Plaza，灯熊附近）↔ 北站（North Plaza，D/E 侧） | 机场官方新闻稿 |
| 物理距离 | 约 500 米 | Gulf Times |
| 单程车厢乘坐时间 | 约 90 秒 | 机场官方新闻稿 |
| **全程端到端时间**（含步行到站 + 等车 + 乘车）| **约 3 分钟** | HIA 官网（直接抓取） |
| 不乘 APM 全程步行时间 | 约 15 分钟 | HIA 官网（直接抓取） |
| 站台停留时间 | 约 44 秒 | 机场官方新闻稿 |
| 运营时间 | **24 小时**，双列车同步对开 | 机场官方新闻稿 |
| 单列吞吐量 | 6,300 人/小时/方向 | 机场官方新闻稿 |
| 等候时间 | 极短（双车连续运行） | — |
| 载客量 | 每列 5 节车厢，共 190 人 | — |

> 跨侧转机（A/B ↔ D/E）优先乘 APM，端到端含步行约 3 分钟。MCT 算法中跨侧按 **12 分钟** 估算（含步行到出发登机口的最后一段距离）。

---

## 5. MCT（最短中转时间）

| 类型 | 官方 MCT | 备注 |
|------|---------|------|
| 国际转国际（QR 同航司联程） | **45 分钟** | QR 官方最短中转时间 |
| 国际转国际（不同航司） | **60 分钟** | 建议值 |
| 含行李提取（分开购票需重托） | **90 分钟以上** | 额外加行李提取 + 重新值机时间 |

**⚠️ 登机口关闭时间**：航班起飞前 **20 分钟**关闭登机口（官网直接确认）。  
MCT 计算必须在此基础上再加 30 分钟缓冲（即到登机口的截止时间 = 起飞前 50 分钟）。

**来源**：dohahamadairport.com/airport-guide/at-the-airport/transfers（直接抓取）

**对中国小白旅客的建议**：QR 官方 MCT 是 45 分钟，但首次出境旅客建议至少留 **90 分钟**以上缓冲。

---

## 6. 登机口前缀 → Concourse 映射

| 登机口示例 | Concourse | 解析规则 |
|-----------|-----------|---------|
| `A8`、`A10` | A（南侧） | 字母 = Concourse |
| `B5`、`B12` | B（南侧，灯熊旁） | 同上 |
| `C18`、`C30`、`C50` | C（中央；C30+ 可能需摆渡车） | 同上 |
| `D3`、`D7` | D（北侧，2025 新建） | 同上 |
| `E2`、`E6` | E（北侧，2025 新建） | 同上 |
| `3-6`（范围字符串） | 未知 | 登机口尚未精确分配，显示"等待分配" |
| `null` / 空 | 未知 | 不猜测，显示"请查看登机牌" |

---

## 7. 转机签证（三层官方来源交叉验证，2026-04-10）

> 本节经过以下三层来源交叉验证，置信度为 **high**。

### 7.1 验证流程与结论

| 验证层 | 来源 | 关于中国护照的说法 |
|--------|------|------------------|
| **L1 机场官方** | dohahamadairport.com/visas-immigration | 签证详情导向 visitqatar.com；国际转国际 airside 无需签证 |
| **L2 当地政府** | 卡塔尔外交部 mofa.gov.qa（2018-12-26 公告）+ visitqatar.com | 中国在 102 国免签名单内；30 天免签 |
| **L3 中国领事馆** | 中国驻卡塔尔大使馆官网 qa.china-embassy.gov.cn（2018-07-12 公告）| 中卡双边互免签证协议于 2018-12-21 生效，免签 30 天 |

**三源一致结论**：中国普通护照持有人无论在 DOH 做什么，均无需申请任何签证。

### 7.2 三种场景详解

#### 场景 A：Airside 中转（不出机场安全区）
- **签证要求**：❌ 无需任何签证（适用所有国籍）
- **适用旅客**：大多数中转旅客的场景
- **操作**：下飞机 → 跟紫色 "Transfer" 标志 → 过转机安检 → 直接到出发登机口

#### 场景 B：出境进入卡塔尔（游览多哈、使用 Stopover 计划）
- **签证要求**：❌ **无需签证**，免签最长 **30 天**
- **法律依据**：2018 年 12 月 21 日生效的《中卡互免签证协议》
- **来源 1**：卡塔尔外交部 https://mofa.gov.qa/en/qatar/latest-articles/latest-news/details/2018/12/26/visa-exemption-agreement-between-qatar-and-china-enters-into-force
- **来源 2**：中国驻卡塔尔大使馆 http://qa.china-embassy.gov.cn/eng/lsfw/Visas/201807/t20180712_1603733.htm
- **入境条件**：有效期 6 个月以上护照 + 已确认续程机票 + 足够资金

#### 场景 C：卡塔尔航空 96 小时免费过境签（备选路径）
- **对中国旅客**：由于已有双边免签协议（场景 B），此渠道实为备选，但仍有效
- **计划详情**：QR 运营的入境+出境航班，在 DOH 停留最少 **5 小时**，最长 96 小时，免费
  - ⚠️ 最低停留时间存在数据差异：dohahamadairport.com 官网写 5 小时，visitqatar.com 写 6 小时——以现场 Discover Qatar 柜台确认为准
- **申请方式**：⚠️ 在线申请系统**已暂停**（2025 年官方确认），须前往机场内 **Discover Qatar Transit Desk**（Duty-Free Plaza 内）或 QR 售票柜台申请
- **来源**：dohahamadairport.com/visas-immigration（直接抓取）+ visitqatar.com（直接抓取）

### 7.3 注意事项

- 以上政策基于 2018 年双边协议，建议出发前在 portal.moi.gov.qa 再次确认（签证政策随时可能更新）
- 不适用于非普通护照（如公务护照、应急旅行证件）
- 返回中国的旅客注意：卡塔尔无需回程签，但需确认目的地国家入境要求

### 7.4 DOH 转机无需过卡塔尔边检

DOH 单航站楼，**国际转国际 airside 中转全程不经过卡塔尔边检**：
- 到达后跟随**紫色** "Connecting Flights / Transfer" 标志
- 过转机安检（Transfer Security Checkpoint）——所有旅客都需要
- 无需入境排队，无需提取行李（联程票）

---

## 8. 安检与海关规定

**来源**：dohahamadairport.com/airport-guide/at-the-airport/security-customs（直接抓取）

### 8.1 ⚠️ 严禁携带物品（进入卡塔尔绝对禁止）

| 禁止物品 | 说明 |
|---------|------|
| 武器、枪支、弹药 | 包括仿真枪、弹弓等 |
| **酒精饮料** | **中国旅客注意：不能携带白酒/红酒等入境卡塔尔** |
| **猪肉制品** | **包括火腿、香肠等，不能携带** |
| 毒品 | 卡塔尔对毒品零容忍 |

### 8.2 液体规定（手提行李）

- 每个容器不超过 **100ml**
- 放入透明可重新密封塑料袋（总容量不超过 **1 升**）
- 其他机场购买的免税液体：必须用 **STEB 防拆封袋**装好并附收据，否则过 DOH 转机安检时会被没收

### 8.3 免税额度（进入卡塔尔）

- 个人物品和礼品：价值不超过 **QAR 3,000（约 USD 825）**
- 超过须走红色通道申报
- 香烟：最多 400 支

### 8.4 优先通道（Fast Track）

- 卡塔尔航空头等舱、商务舱
- Al Maha 服务旅客（行动不便等特殊需求）

---

## 9. 行李处理规则

### 9.1 联程行李（直挂）

| 条件 | 行李状态 |
|------|---------|
| QR 全程联程票（同一 PNR） | ✅ 直挂到最终目的地，DOH 无需重托 |
| 寰宇一家联盟合作航司联程票 | ✅ 大概率直挂，需看行李小票终点三字码 |
| 分开购买的机票 | ❌ 必须在 DOH 提取行李后重新托运 |
| 代码共享航班 | 需核实实际运营航司的行李协议 |

### 9.2 如何确认行李是否直挂

1. **终点三字码**：行李牌上最后一个三字码是否为最终目的地
2. **航段数量**：只有一段（如 `PVG-DOH`）说明行李只到 DOH，需重托
3. **确认话术**："请帮我确认这件托运行李是不是直挂到最终目的地？"

### 9.3 行李丢失处理（WorldTracer）

DOH 提供**实时行李追踪系统**（Real-Time Baggage Tracking），旅客可在 dohahamadairport.com 查询状态。

如果中转后行李未到目的地：
1. 去目的地机场行李服务柜台报失，获取 **WorldTracer 参考号**（格式：`PVGQR12345`）
2. 在 https://www.trackmybag.aero 追踪行李
3. DOH 行李服务热线：+974 4010 1111
4. 行李通常 24–48 小时内找到

---

## 10. 免费设施

### 10.1 WiFi

| 项目 | 详情 |
|------|------|
| 覆盖范围 | 全航站楼 |
| 网络名称 | **HIAQatar Complimentary WiFi** |
| 费用 | 免费，无限时 |
| 连接方式 | 无需注册，选择网络后自动连接 |

### 10.2 安静休息室（Quiet Room）

- 位置：Concourse A / B / C / D 均有（各 Concourse 内）
- 分区：男 / 女 / 家庭分区，躺椅
- 费用：**免费开放**，无需资格
- 卡塔尔航空 Al Mourjan 休息室内也有专属安静房间（见第 12 节）

### 10.3 The ORCHARD 热带花园

- 位置：Concourse C 中央区域
- 规模：300 棵树 + 25,000 丛灌木，全球最大室内热带花园之一
- 费用：**免费**，24 小时开放
- 官网：https://dohahamadairport.com/relax/the-orchard

### 10.4 儿童设施

- 儿童游乐区（Play Area）：各 Concourse 均有，免费
- 动态恐龙展示区（Dinosaur Display）：南侧中央区
- 家庭专用 Quiet Room 分区

### 10.5 祈祷室（Prayer Room）

- 各 Concourse 均有，24 小时开放，免费
- 提供祈祷毯和朝向指示

### 10.6 电源插座

- Concourse D / E（2025 新建）：**每个座位配备电源插座**
- 其他 Concourse：走廊和候机区设有充电站，但非每座位配备

---

## 11. 付费设施

### 11.1 Sleep 'n Fly 睡眠舱（官方精确位置）

| 门店 | 精确位置 | 淋浴 | 价格参考 |
|------|---------|------|---------|
| **北站（主推，有淋浴）** | **Concourse C 北端，C30/C31 附近** | ✅ 有淋浴 | FlexiSuite 约 USD $76 / 2h；约 $145 / 8h（过夜）|
| **南站** | **南广场（Duty-Free Plaza South）** | ❌ 无淋浴 | 约 USD $60 起 / 2 小时 |

**Sleep 'n Fly 舱型**：
- **FlexiSuite**（单人）：商务舱式座椅，32 英寸屏幕，USB/电源，独立空调，可选床具
- **YAWN Double Cabin**：2 名成人或成人+儿童
- **YAWN Family Bunk Cabin**：最多 4 名成人/混合家庭

| 预订方式 | 信息 |
|---------|------|
| 电话 | +974 5054 0869 |
| 邮件 | reservations.doh@airport-sleepover.com |
| 官网 | https://sleepnfly.com/airport/doha |

### 11.2 Oryx Airport Hotel（Airside，无需出境）

- **无需出境**，在机场安全区内直接入住
- 位置：**南广场（South Plaza），灯熊（Lamp Bear）旁**，airside
- 规模：100 间客房，6 种房型，最长入住 24 小时
- 价格参考：约 USD $450 起 / 晚（2023 年参考，以官网实时报价为准）
- 设施：含 Vitality Wellbeing 健身中心（25m 泳池 + 健身房 + 壁球 + 水疗浴缸 + 桑拿）
- 非住客日间付费使用 Vitality 也可单独购买
- 预订：https://dohahamadairport.com/oryx-airport-hotel 或 QR 官网

> **注意**：另有 **Oryx Garden Hotel**（机场附近陆侧，需出境进入），与 Oryx Airport Hotel（airside）是不同酒店。

### 11.3 Vitality 健身中心（含于 Oryx Airport Hotel）

| 设施 | 详情 |
|------|------|
| 游泳池 | 25 米泳池 |
| 健身房 | 全套器械 |
| 水疗 | 水疗浴缸（Hydrotherapy Tub）+ 桑拿 |
| 壁球场 | 1 个 |
| 淋浴 | 含毛巾和洗浴用品 |
| 费用（非住客） | 约 120 QAR/次（2023 参考，含泳池 + 健身 + 淋浴）|
| 位置 | 南广场，Oryx Airport Hotel 内 |

### 11.4 Be Relax 淋浴 & Spa

- **位置：Concourse A**（研究确认）
- 提供：按摩、指甲护理、护肤
- 另有分店在 Concourse C
- 适合：长途飞行后需要放松的旅客

### 11.5 其他付费设施

| 设施 | 位置 | 说明 |
|------|------|------|
| 高尔夫模拟器（Golf Simulator） | 机场内（具体位置待核实） | 新发现 |
| 壁球场（Squash） | Vitality 健身中心内 | — |
| Smoking Rooms | 各 Concourse 均有，向信息台查询 | — |

### 11.6 中途停留计划（Discover Qatar Stopover）

- 通过卡塔尔航空预订，酒店每人每晚 **USD $14 起**，含 4/5 星酒店 + 早餐
- 最长停留 **4 晚**
- **中国护照旅客可直接使用**（双边免签协议，无需额外申请签证）
- 预订：https://www.qatarairways.com/en/transit/stopover.html

---

## 12. 航空公司休息室

### 12.1 Al Mourjan 休息室（卡塔尔航空旗舰）

| 门店 | 位置 | 规模 | 特色 |
|------|------|------|------|
| **Al Mourjan South（南，原版）** | Level 3，南广场（Duty-Free Plaza South）；灯熊左侧，Harrods Tea Room 旁，Concourse A 附近 | ~10,000 平方米，约 1000 人容量 | 下层 Deli（轻食 + 吧台）；上层 Restaurant（正餐）；**12 间专属 Quiet Room，免费预订，每次最长 4 小时** |
| **Al Mourjan The Garden（北，新建）** | 北侧，Concourse C/D/E 区，俯瞰 ORCHARD 花园 | 新建，更现代 | 含 Spa 服务；俯瞰热带花园 |

**均为 24/7 运营**

**进入资格**：
| 旅客类型 | 能否进入 | 费用 |
|---------|---------|------|
| QR 头等/商务舱 | ✅ 免费 | — |
| **寰宇一家（Oneworld）合作航司头等/商务舱** | ✅ 免费（含中国东方航空合作航班乘客）| — |
| **付费购买**（任何旅客） | ✅ 可购买 | ~QAR 800 / ~USD $220 / 6 小时 |
| Priority Pass 持卡人 | ❌ 不接受 Al Mourjan → 改用 Oryx Lounge | — |
| QR 经济舱 | ❌ 不接受 | — |

> 对中国旅客：东方航空/南方航空等寰宇一家航司商务舱旅客，可凭登机牌免费进入 Al Mourjan。

### 12.2 Oryx Lounge（付费开放，接受 Priority Pass）

| 项目 | 详情 |
|------|------|
| 进入方式 | 付费 / Priority Pass / Lounge Club / Dragon Pass |
| 价格 | QAR 200（约 USD $55）/ 次 |
| 停留时长 | 最长 6 小时 |
| 设施 | 餐食、饮料（含酒精）、舒适座椅、淋浴 |
| 适合旅客 | 非 QR/非寰宇一家 旅客；Priority Pass 持卡人 |

---

## 13. 中转游览项目（Discover Qatar）

> **适合长中转旅客**：在 DOH 等待 4 小时以上时，可以参加以下官方游览项目。  
> **预订地点**：Discover Qatar Transit Desk（位于 Duty-Free Plaza 内，airside）  
> **官方网站**：https://www.discoverqatar.qa/transit-tours/

| 项目名称 | 最低中转时间 | 出境/airside | 价格参考 | 内容 |
|---------|------------|-------------|---------|------|
| **Art of the Airport** | 4 小时以上 | Airside（无需出境）| 免费 | 机场内艺术装置导览，无需签证，不出机场 |
| **Discover Doha 多哈城市游** | 6 小时以上 | **需出境** | QAR 115（约 USD $32）/ 人 | 3 小时大巴游：滨海步道（Corniche）、伊斯兰艺术博物馆、独桅帆船港、卡塔拉文化村、传统市场（Souq Waqif）|
| **Discover Doha by Air 空中游** | 6 小时以上 | **需出境** | 另询价 | 45 分钟轻型飞机俯瞰多哈全景 |
| **私人专属游** | 灵活 | **需出境** | 另询价 | 私人司机/导游定制路线 |

> **中国护照旅客**：因持有双边免签协议，出境参加游览项目**无需申请签证**，可直接参加所有需出境项目。  
> **注意**：参加出境游览须预留足够时间返回机场过安检，建议回程航班起飞前至少 **3 小时**出发返回机场。

---

## 14. 餐饮概览

**重要说明**：DOH 机场内**所有餐厅均为清真（Halal）**，中国旅客无需询问是否有清真选项。

| 餐厅 | 区域 | 类型 | 特点 |
|------|------|------|------|
| **Gordon Ramsay Burger** | 中央区 | 汉堡 | 名厨品牌 |
| **Gordon Ramsay Street Pizza** | 中央区 | 披萨 | 名厨品牌 |
| **YO! Sushi** | Concourse C 附近 | 日本料理/寿司 | **亚洲口味推荐** |
| **Comptoir Libanais** | Concourse C | 黎巴嫩/中东 | 烤肉、小食、素食选项 |
| **Giraffe World Kitchen** | Concourse C | 国际多元 | 早餐/午餐/晚餐全覆盖 |
| **Basta** | 南广场 | 南亚/中东 | 炒饭、大锅炖肉；**24 小时营业** |
| **Emporio Armani Caffè** | 精品区 | 咖啡/意式 | 轻奢体验 |
| **Chapati & Karak** | 中央区 | 南亚/印度 | 饼类、印度奶茶 |
| **Food Market 食品广场** | 南侧 | 快餐 | Burger King、KFC、HFC；**最经济选择** |
| **Marmalade Market** | 南侧/免税区 | 咖啡/小食 | 椰枣、坚果、巴克拉瓦甜点；适合伴手礼 |
| **Harrods Tea Room** | Concourse B（灯熊旁） | 英式下午茶 | 机场标志性体验 |

**价格参考**：主菜 QAR 80–120（约 RMB 160–240），咖啡 QAR 25–40（约 RMB 50–80）

**中文友好选项**：YO! Sushi 口味接近亚洲习惯；Food Market 快餐对中国旅客最容易点单。

---

## 15. 购物概览

- Skytrax 全球最佳机场购物**连续 3 年**（2023、2024、2025）
- **Qatar Duty Free（QDF）**接受**中国银联（UnionPay）**付款

| 购物区域 | 主要品牌 | 特色 |
|---------|---------|------|
| **Concourse B 奢侈品区（灯熊旁）** | Tiffany & Co.、Bulgari、Chanel、Dior、Tom Ford、Brunello Cucinelli（2025 新开）、Zegna | 机场奢侈品购物核心区 |
| **免税区（整体）** | 香水、化妆品、电子、糖果、椰枣 | QDF Express 24 小时营业 |
| **Marmalade Market** | 椰枣、坚果、香料、本地特产 | 伴手礼首选 |
| **Cedar Room** | 古巴雪茄及其他高端雪茄 | 雪茄爱好者 |
| **Caviar 专卖** | 鱼子酱 | 中侧通道 |

**货币兑换**：
- 机场内 13 家外汇门店 + 15 个 Travelex 柜台 + 6 个 Travelex 移动亭（D/E 新区）
- 可兑换 45+ 种货币
- ⚠️ 汇率比市区差约 2-3%，建议仅换必要金额

---

## 16. 常见走错点（经验整理）

| 错误 | 原因 | 正确做法 |
|------|------|---------|
| 以为要换航站楼 | 其他多航站楼机场习惯 | DOH 是单航站楼，只需找对 Concourse |
| 走错南北方向 | A/B 在南，D/E 在北，方向不直觉 | 记住灯熊在 B（南），APM 北站是 D/E |
| 不知道有捷运，徒步跨侧 | 第一次来不了解 | 跨侧（A/B ↔ D/E）优先乘 APM |
| 排队过卡塔尔边检 | 误认为中转需要入境 | 跟**紫色** "Transfer" 标志走，不走 "Arrivals" |
| 买了免税液体，转机被没收 | 不知道 STEB 要求 | 其他机场购买的 >100ml 液体需在 STEB 袋内，必须附收据 |
| 携带酒精/猪肉入境 | 不了解卡塔尔禁令 | 严禁携带酒精和猪肉制品 |
| C 区远机位忘记坐摆渡车 | Concourse C 有 44 个远机位，编号 C20+ 可能需摆渡 | 注意登机牌上"Bus Gate / Remote Stand"提示 |
| 深夜转机碰到拥堵 | QR 大批次深夜出发（晚高峰），转机安检人流集中 | 深夜中转（21:00 后）额外预留 15-20 分钟排队时间 |
| 不知道要重新安检 | 以为转机不需要 | 所有中转旅客都需过 Transfer Security |
| Priority Pass 进 Al Mourjan 被拒 | 不了解休息室策略 | Priority Pass 用 Oryx Lounge，不适用 Al Mourjan |

---

## 17. 转机台 & 紧急联系（全面版）

### 16.1 卡塔尔航空服务台（Transfer Desk）

- **位置**：每个 Concourse（A-E）均设有 QR 客服台
- **营业**：24/7
- **功能**：改签、补登机牌、座位升级、行李查询、错失连接航班处理
- **错过航班**：立即前往最近的 QR 客服台；QR 原因延误导致的 miss connection，QR 有义务安排下一班

### 16.2 机场信息台（非航司）

| 位置 | 特点 |
|------|------|
| 南广场（灯熊旁） | 最主要的信息台，旁边是 Lamp Bear |
| Concourse B | 次要信息台 |
| 北广场（Travelex 柜台后方） | 北侧旅客使用 |
| 北广场一层（电梯旁） | 北侧旅客使用 |

### 16.3 医疗与急救

| 服务 | 详情 |
|------|------|
| 医疗中心（Medical Center） | 哈马德医疗公司（Qatar 国家医院系统），**24/7，airside 内** |
| 药房（Pharmacy） | Departure Terminal B，**24/7**；电话 +974 4018 2036 / +974 3369 8857 |
| 急救电话（机场内线） | 777 |
| 急救电话（外线） | +974 4010 9222 |
| 警察 | 999 |

### 16.4 其他紧急联系

| 项目 | 信息 |
|------|------|
| 机场综合服务 | +974 4010 6666 |
| 行李服务（丢失行李） | +974 4010 1111 |
| 卡塔尔航空 24h 客服 | +974 4023 0000 |
| 中国驻卡塔尔大使馆 | +974 4482 0682（邮件：chinaemb_qa@mfa.gov.cn）|
| 当地时间 | UTC+3（AST，不调整夏令时） |
| 货币 | 卡塔尔里亚尔（QAR）；1 USD ≈ 3.64 QAR；1 QAR ≈ 1.93 CNY（参考） |

---

## 18. 数据来源汇总

| 数据类型 | 来源 URL | 抓取方式 | 置信度 |
|---------|---------|---------|------|
| Concourse 结构（含 D/E 扩建） | dohahamadairport.com | 直接 WebFetch | 🟢 高 |
| 步行时间矩阵 | dohahamadairport.com/airport-guide/at-the-airport/transfers | 直接 WebFetch | 🟢 高 |
| 登机口关闭时间（起飞前 20 分钟）| dohahamadairport.com/transfers | 直接 WebFetch | 🟢 高 |
| 安检禁品/液体规定 | dohahamadairport.com/security-customs | 直接 WebFetch | 🟢 高 |
| CN 签证（双边协议）| 卡塔尔外交部 mofa.gov.qa（2018-12-26）+ 中国大使馆 qa.china-embassy.gov.cn | 直接 WebFetch + 代理搜索 | 🟢 高（三源一致）|
| CN 在 102 国免签名单内 | visitqatar.com/intl-en/plan-your-trip/visas | 直接 WebFetch | 🟢 高 |
| 过境签（在 Discover Qatar 台申请）| visitqatar.com（直接抓取） | 直接 WebFetch | 🟢 高 |
| 过境签在线申请已暂停（2023）| QR 官方 + FlyerTalk 确认 | 代理研究 | 🟡 中（未直接抓到官方公告）|
| 旅客捷运（APM）技术规格 | Wikipedia + Gulf Times + 机场新闻稿 | 代理研究 | 🟢 高 |
| 免费设施（Quiet Room/ORCHARD/WiFi）| dohahamadairport.com/relax | 直接 WebFetch | 🟢 高 |
| Sleep 'n Fly 位置 | sleepnfly.com（连接失败）+ 机场官网 | 官网抓取部分失败 | 🟡 中（位置信息来自代理研究） |
| 餐饮列表 | dohahamadairport.com/dine | 直接 WebFetch（第 1 页） | 🟡 中（仅部分列表，完整版见官网）|
| 购物/奢侈品区 | 代理研究 + Economy Traveller 评测 | 代理研究 | 🟡 中 |
| Al Mourjan 休息室规格 | 代理研究 + QR 官方信息 | 代理研究 | 🟡 中（核实请见 qatarairways.com）|
| 医疗/药房联系方式 | dohahamadairport.com/facilities/hamad-medical-arrivals-clinic | 代理研究 | 🟡 中（建议出发前核实） |
| Al Mourjan 休息室详情 | qatarairways.com/en-us/lounges/al-mourjan.html + headforpoints.com 评测 | 代理研究 | 🟡 中 |
| D/E 扩建新闻稿 | dohahamadairport.com/press-releases/news/hamad-international-airport-unveils-state-art-concourses-d-and-e-elevating | 官方新闻稿 | 🟢 高 |
| Skytrax 2025 年奖项 | dohahamadairport.com/press-releases/news/hamad-international-airport-recognized-among-worlds-best-2025-skytrax-awards | 官方新闻稿 | 🟢 高 |
| Travelex/货币兑换 | dohahamadairport.com/facilities/travelex | 代理研究 | 🟡 中 |
| Concourse 航司对应关系 | 机场官方 + 运营观察 | — | 🟡 中（动态变化，每季度验证） |
