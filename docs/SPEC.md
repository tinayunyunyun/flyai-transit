# flyai-transit 业务规则规范

> S2/S3/S4/S5 并行会话以本文档为业务逻辑的唯一权威参考。
> 每条规则使用四列格式：**输入 → 判断逻辑 → 输出 → 来源层级**。
>
> 来源：从 v1.3 SKILL.md + v3 方案（mossy-drifting-lecun.md）中提炼

---

## 第 1 节：MCT（最短中转时间）量化算法

### 1.1 算法流程

| 输入 | 判断逻辑 | 输出 | 来源层级 |
|------|---------|------|---------|
| `transit_airport.mct_international_minutes` | 读取 `knowledge/airports/{code}.md` 中人工 curated 的官方 MCT | `mct_minutes: int \| None` | 🟢 规则（机场官方） |
| `inbound_flight.departure_gate`、`outbound_flight.departure_gate` | 根据登机口间距估算步行时间（机场特定） | `walk_minutes: int` | 🟢 规则（curated 地图） |
| `queues[checkpoint].wait_minutes` | 累加各关卡等待时间（入境审查 + 安检 + 行李提取） | `queue_minutes: int` | 🟢 规则（官方）/ 🟡 经验（flightqueue 代理） |
| `transit_duration_minutes` | `actual_need = walk + queue + 30分钟登机截止` | `actual_need_minutes: int` | 计算值 |
| `transit_duration_minutes` 对比 `max(mct, actual_need)` | 比较后确定时间压力等级 | `time_pressure: TimePressure` | 计算值 |

### 1.2 时间压力分级阈值

**设计原则**：面向首次出境的小白旅客，容错空间要大。阈值基于机场 MCT 动态计算，
无 MCT 数据时退化为保守固定值。未来支持按机场可配置。

**动态阈值公式**（以机场官方 MCT 为基准）：

| 缓冲时间 | 标签 | 行为 |
|---------|------|------|
| > MCT × 2.0 | `relaxed`（宽松） | 可加入休息/餐饮/免税店建议 |
| MCT × 1.0 ~ MCT × 2.0 | `normal`（正常） | 输出标准行动卡 |
| < MCT × 1.0 | `tight`（紧张） | 加粗所有关键动作，删除低优先级建议，提示"时间非常紧张" |

**无 MCT 数据时的保守固定值**（小白友好）：

| 缓冲时间 | 标签 |
|---------|------|
| > 120 分钟 | `relaxed` |
| 60-120 分钟 | `normal` |
| < 60 分钟 | `tight` |

> 来源说明：阈值为产品设计的经验启发值，非机场官方标准。选择偏保守的 60/120 分钟
> （而非行业常见的 45/90）是因为目标用户是首次出境旅客，需要更大容错空间。

### 1.3 DOH 专属步行时间估算

DOH（哈马德国际机场）是单航站楼 + 5 个 concourse（A/B/C/D/E）的结构。
步行时间取决于涉及哪些 concourse，而不是航站楼号。

**布局**：A/B 在南侧，D/E 在北侧，C 在中间连接两区。

**官方步行时间矩阵**（来源：dohahamadairport.com/transfers）：

| 起点（转机安检） → 终点 | Concourse A | Concourse B | Concourse C | Concourse D | Concourse E |
|------------------------|-------------|-------------|-------------|-------------|-------------|
| 转机厅 A | 1-5 分钟 | 4-6 分钟 | 2-8 分钟 | 10-11 分钟 | 9-11 分钟 |
| 转机厅 B | 2-6 分钟 | 3-5 分钟 | 2-8 分钟 | 10-11 分钟 | 9-11 分钟 |
| 转机厅 D | 10-14 分钟 | 11-14 分钟 | 6 分钟 | 1-3 分钟 | 2-3 分钟 |
| 转机厅 E | 10-14 分钟 | 11-14 分钟 | 6 分钟 | 2-3 分钟 | 1-2 分钟 |

> 来源：哈马德机场官网 https://dohahamadairport.com/airport-guide/at-the-airport/transfers

**简化估算规则**（供 MCT 算法使用）：

| 路径类型 | 预计时间（含步行+等候） | 交通方式 |
|---------|---------------------|---------|
| 同侧 concourse（A↔B 或 D↔E） | 3-6 分钟 | 步行 |
| 中间连接（C↔任意） | 2-8 分钟 | 步行 |
| **跨侧（A/B ↔ D/E）** | **10-14 分钟** | 步行或乘坐旅客捷运列车 |

**旅客捷运列车（Automated People Mover）详细信息**：

| 项目 | 数据 |
|------|------|
| 厂商 | Doppelmayr（缆索驱动，橡胶轮胎） |
| 路线 | 南站（A/B 侧，"灯熊"雕塑旁）↔ 北站（D/E 侧），约 500 米 |
| 单程时间 | **约 90 秒** |
| 站台停留 | 约 44 秒 |
| 运营时间 | **24 小时**，双列车同步对开 |
| 吞吐量 | 6300 人/小时/方向 |
| 等候时间 | 极短（双车连续运行，通常无需等候） |
| 载客量 | 每列 5 节车厢，共 190 人 |

> 来源：Wikipedia "Hamad International Airport" 条目 + Gulf Times 2016 年报道
> + dohahamadairport.com 官方新闻稿

**计算建议**：跨侧路径（A/B ↔ D/E）在 MCT 算法中建议统一按 **12 分钟** 估算
（含步行到站台 + 等车 + 乘车 + 步行到登机口）。

---

## 第 2 节：行李重托运 — 三级优先判断

### 2.1 优先级层级

高优先级覆盖低优先级。以适用的最高级别为准。

| 级别 | 证据 | 判断逻辑 | 输出 | 来源层级 |
|------|------|---------|------|---------|
| **1**（最高） | **柜台工作人员确认 + 行李小票/回执** | 值机柜台明确确认 + 行李小票终点三字码 == 最终目的地 → `likely_through`；小票仅到中转机场或柜台说需重托 → `recheck_required` | `BaggageDecision(verdict, judgment_level=1)` | 🟢 规则 |
| **2** | **票务结构 + 第三方接口** | 同一预订/联程/代码共享/联盟 + 航司官方规则/IATA Interline 协议查询：`likely_through`（附条件）；分开购票/不同航司/无协议：`recheck_required` | `BaggageDecision(judgment_level=2)` | 🟢 规则（航司政策） |
| **3**（最低） | **通用经验** | 信息不足的默认回答："大概率需要重新托运" + 教用户查看行李小票和问柜台 | `BaggageDecision(judgment_level=3)` | 🟡 经验 |

> 设计说明：v1.3 原为四级（小票、柜台、票务、经验分开），现合并为三级 ——
> 柜台确认和行李小票属同一场景（都是值机时获得），票务结构和第三方接口
> 属同一信息层（都是可编程验证的规则数据）。

### 2.2 如何看行李小票（每次回答必须包含）

输出中必须始终包含以下指引：

1. **终点三字码**：小票条形码挂条上最后一个三字码是否为最终目的地
2. **航段数量**：如果只有一段（如 `PVG-NRT`），说明行李只到中转机场
3. **INTERLINE / ONLINE 标记**：跨航司或同航司转运标识
4. **确认话术**：告诉用户去柜台问："请帮我确认这件托运行李是不是直挂到最终目的地"

### 2.3 信息冲突处理

当航司 App 显示、订单页信息、客服口头说法互相矛盾时：
**行李小票实物打印 + 现场柜台面对面确认的优先级高于所有数字/口头来源。**

---

## 第 3 节：签证 / 入境规则 — 白名单机制

### 3.1 白名单架构

```
visa_whitelist.json
  └── entries: { airport_iata → VisaRule[] }
       └── VisaRule: {
             nationality, max_hours, conditions[],
             verdict, confidence, source_urls[], fetched_at
           }
```

### 3.2 决策流程

| 步骤 | 输入 | 判断逻辑 | 输出 | 来源层级 |
|------|------|---------|------|---------|
| 1 | `transit_airport + nationality + transit_hours` | 在 `visa_whitelist.json` 中查找匹配条目 | 匹配 / 未匹配 | — |
| 2a | 匹配成功，所有条件满足 | 返回白名单中的判定结果 + 条件列表 | `VisaCheck(verdict, confidence="high")` | 🟢 规则 |
| 2b | 匹配成功，部分条件不确定 | 降低置信度返回 | `VisaCheck(verdict, confidence="medium")` | 🟢 规则 |
| 2c | **未匹配** | **一律返回 unknown** — 绝不猜测，绝不用经验数据替代签证结论 | `VisaCheck(verdict="unknown", confidence="low")` | ⚪ 未知 |

### 3.3 DOH 96 小时过境免签（TWOV）

卡塔尔给予中国护照持有人过境免签，**但需满足以下条件**：

| 条件 | 详情 |
|------|------|
| 最长停留 | 96 小时 |
| 续程机票 | 必须持有已确认的续程航班机票 |
| 住宿 | 可能需要酒店预订（政策有变化） |
| 出入境口岸 | 必须通过哈马德国际机场出入境 |
| 来源 | 卡塔尔内政部 + 中国驻卡塔尔大使馆 |

**关键约束**：输出中绝不允许出现"肯定可以过境免签"。必须始终包含：
- 所有适用条件的完整列表
- 免责声明："过境免签涉及多项条件，请以卡塔尔航空值机柜台和机场边检为准"

### 3.4 入境决策（独立于签证判断）

部分机场即使转机也需要过边检：

| 机场 | 是否需要入境 | 备注 |
|------|------------|------|
| NRT/HND | 是（日本要求转机旅客入境） | 必须提取行李过海关后再重新托运 |
| HKG | 否（国际转机有 airside 通道） | 分开购票时除外 |
| SIN | 否（樟宜有转机区） | 不离开转机区即可 |
| ICN | 否（24 小时内 TWOV） | 需确认最新 TWOV 政策 |
| DOH | 否（哈马德有 airside 转机通道） | 单航站楼，转机无需过边检 |

### 3.5 禁止输出（回归测试目标）

以下内容绝不允许出现在任何输出中：
- "Shore Pass" / "岸上许可"（这是邮轮概念，与航空转机无关）
- "肯定可以过境免签" / 任何无条件的签证肯定表述
- 未引用 `visa_whitelist.json` 条目的签证结论

---

## 第 4 节：Mode B — 延误应急逻辑

### 4.1 核心公式

```
remaining_transit = original_transit - delay_minutes
判定结果：
  CAN_MAKE_IT  → remaining > actual_need + 15 分钟安全余量
  UNLIKELY      → actual_need < remaining ≤ actual_need + 15 分钟
  IMPOSSIBLE    → remaining < actual_need
```

### 4.2 响应协议

| 判定 | 响应内容 |
|------|---------|
| `can_make_it` | 抢时间方案：请求机组优先下机、跳过非必要环节、直奔转机安检/登机口。行李状态不明时：优先确保人能登机，行李问题后续解决。 |
| `unlikely` | 抢时间方案 + **备选航班推荐** + 改签信息。建议：尽量赶，但同时准备好 Plan B。 |
| `impossible` | 改签指南 + **备选航班推荐**：去哪里改签、航司应承担什么、需要保留哪些凭证、延误险如何理赔。联程票优先说明航司改签责任；非联程票明确说明风险更高。 |

### 4.3 备选航班推荐

当判定为 `unlikely` 或 `impossible` 时，**必须**提供备选航班列表：

**数据来源**：调用 Aviationstack 查询同日从中转机场出发、飞往同一目的地的后续航班。

**推荐逻辑**：

| 优先级 | 筛选条件 | 说明 |
|--------|---------|------|
| 1（最优） | 同航司后续直飞航班 | 联程票改签最方便，航司有义务安排 |
| 2 | 同联盟航司航班 | 寰宇一家/星空联盟内签转相对顺畅 |
| 3 | 其他航司航班 | 非联程票可能需自费购买 |

**输出字段**：`alternative_flights: list[AlternativeFlight]`，每个备选航班包含：

| 字段 | 类型 | 说明 |
|------|------|------|
| `flight_iata` | `str` | 航班号（如 "QR789"） |
| `airline_name` | `str` | 航司名称 |
| `scheduled_departure` | `datetime` | 计划起飞时间 |
| `scheduled_arrival` | `datetime` | 计划到达时间 |
| `gate` | `str \| None` | 登机口（如已知） |
| `same_airline` | `bool` | 是否与原航班同航司 |
| `rebooking_note` | `str` | 改签建议（如"联程票可免费改签"/"需自行购买"） |

> 注意：备选航班查询会消耗 Aviationstack 配额。应优先读缓存，
> 无缓存时一次查询即可（同机场同目的地当天航班），结果缓存 10 分钟。

### 4.4 必须输出的量化字段

每个 Mode B 响应必须包含以下量化字段：

| 字段 | 类型 | 说明 |
|------|------|------|
| `mct_minutes` | `int \| None` | 官方 MCT（如已知） |
| `remaining_transit_minutes` | `int` | 延误后剩余中转时间 |
| `actual_need_minutes` | `int` | 计算出的最短转机需求 |
| `verdict` | `DelayVerdict` | CAN_MAKE_IT / UNLIKELY / IMPOSSIBLE |
| `alternative_flights` | `list[AlternativeFlight]` | 备选航班列表（`unlikely`/`impossible` 时必填） |

### 4.4 实时位置（可选增强）

当 `flight_status == "active"` 且 `live` 对象存在时：
- 在小地图上展示航机位置（Leaflet + OpenStreetMap，免费无 token）
- 显示速度、高度、航向，让用户直观感受延误情况
- 当 `flight_status != "active"` 或 `live == null` 时：隐藏地图，显示文字状态

---

## 第 5 节：DOH 登机口前缀 → Concourse 映射

### 5.1 结构说明

哈马德国际机场（DOH）没有航站楼号码的概念。其结构为：
- **1 个主航站楼**
- **5 个 concourse**：A、B、C、D、E

Aviationstack API 对 DOH 返回 `departure.terminal = null`（这不是 bug）。
Concourse 信息编码在登机口的前缀字母中。

### 5.2 映射逻辑

```python
def parse_gate_prefix(gate: str) -> ConcourseMapping:
    """
    输入：Aviationstack 返回的登机口字符串

    规则：
      1. 以字母（A-E）开头：字母 = concourse，数字部分 = 登机口号
         "C18" → concourse="C", gate_number=18, is_range=False
         "B9"  → concourse="B", gate_number=9, is_range=False
      2. 包含 "-" 且以数字开头：范围值，concourse 未知
         "3-6" → concourse=None, gate_number=None, is_range=True
      3. 为 None 或空字符串：全部未知
      4. 以非 A-E 字母开头：记录日志警告，视为未知
    """
```

### 5.3 Concourse 信息（curated 写入 `knowledge/airports/doh.md`）

| Concourse | 主要航司 | 典型航线 | 备注 |
|-----------|---------|---------|------|
| A | 卡塔尔航空（区域航线） | 中东、南亚 | 较新的扩建区域 |
| B | 卡塔尔航空（远程航线） | 欧洲、美洲 | 高端休息室入口 |
| C | 卡塔尔航空（远程航线） | 亚太、非洲 | 免税店集中 |
| D | 合作伙伴航司 | 寰宇一家联盟 | 共用设施 |
| E | 低成本 / 包机 | 不固定 | 设施较简单 |

> 航司与 concourse 的对应关系会变化。`doh.md` 中的 curated 数据应每季度验证一次。
> 登机口分配是动态的——以上为典型模式，非硬性规则。

### 5.4 跨 Concourse 转机

| 路径类型 | 方式 | 预计时间 | 来源 |
|---------|------|---------|------|
| 同侧（A↔B 或 D↔E） | 步行 | 3-6 分钟 | 🟢 机场官网 |
| 中间连接（C↔任意） | 步行 | 2-8 分钟 | 🟢 机场官网 |
| 跨侧（A/B ↔ D/E） | 步行或捷运 | 10-14 分钟 | 🟢 机场官网 |

> 旅客捷运单程仅 90 秒，但算上步行到站台和从站台到登机口的距离，
> 跨侧总时间仍为 10-14 分钟。MCT 算法中建议按 12 分钟估算。

---

## 第 6 节：数据来源分层系统

### 6.1 通用决策流

输出中的每一条事实性声明都遵循以下四步级联：

| 步骤 | 来源 | 徽章 | 使用场景 |
|------|------|------|---------|
| 1 | 人工 curated 硬规则（`knowledge/`） | 🟢 规则 | 白名单事实，附官方 URL |
| 2 | 实时数据获取（Aviationstack / flightqueue 等） | 🟢 规则 | API 响应，附 `fetched_at` 时间戳 |
| 3 | 人工 curated 经验（`knowledge/experiences/`） | 🟡 经验 | 真实旅客反馈，附原帖 URL |
| 4 | 兜底 | ⚪ 未知 | "请以航司柜台/机场官方为准" |

### 6.2 来源字段约定

每个业务模型都继承 `SourcedModel`，自动携带三个扁平字段：

```python
class SourcedModel(BaseModel):
    source_type: SourceType  # "rule" | "experience" | "unknown"
    source_url: str | None   # 官方页面 / 原帖链接
    fetched_at: datetime | None  # 数据获取时间
```

### 6.3 特殊规则：签证来源限制

签证结论只允许使用步骤 1 或步骤 4。步骤 2-3 禁止用于签证判定。
经验数据可以作为补充上下文出现，但绝不允许作为签证判定的依据。

---

## 第 7 节：Aviationstack 集成注意事项

### 7.1 已知怪癖（Phase 0 实测发现）

| 怪癖 | 影响 | 应对方案 |
|------|------|---------|
| DOH 的 `departure.terminal = null` | 不是 bug——单航站楼机场没有航站楼号概念 | 使用登机口前缀 → concourse 映射（见第 5 节） |
| `arrival.baggage = null`（覆盖率低） | 无法确定行李传送带号 | 输出中省略，不猜测 |
| `airport.name` 过时（返回"Doha International"而非"Hamad International"） | 显示错误名称 | 始终以 IATA 代码为主键，不信任 `airport.name` |
| `gate` 可能是范围值如 `"3-6"` | 无法确定精确 concourse | `ConcourseMapping(is_range=True)`，显示"登机口尚未分配" |
| 免费版包含 `live` 对象 | 意外的 Mode B 加分项 | 当 `flight_status=="active"` 时使用，否则隐藏 |

### 7.2 配额预算（Phase 1）

| 用途 | 预算 | 策略 |
|------|------|------|
| 开发调试 | ≤30 次 | 默认 `AVIATIONSTACK_USE_FIXTURE=1` |
| 演示展示 | ≤20 次 | 10 分钟缓存强制开启 |
| 评估/测试 | 0 次 | 100% 使用 fixture |
| 应急缓冲 | ~46 次 | — |

### 7.3 三层配额防护

1. `AVIATIONSTACK_USE_FIXTURE=1` 环境变量（默认开启）→ 零 API 调用
2. `@cached(ttl=600)` 磁盘缓存 → 同一查询 10 分钟内只调一次
3. `MAX_CALLS_PER_DAY=20` 硬上限 → `QuotaExceededError` + 过期缓存兜底
