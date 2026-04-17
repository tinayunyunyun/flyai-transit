# S2 — Backend Core 五个业务模块

## 1. 项目背景
`flyai-transit` 国际中转智能产品的后端业务逻辑模块。S1 会话已完成架构契约和 Pydantic schema，现在进入实现阶段。
- 技术栈：Python 3.11+ / Pydantic v2 / pytest
- 仓库根目录：`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`
- 关键目录：`app/core/` 是你的唯一工作目录
- **必须先读的文件**：
  - `flyai-transit/docs/SPEC.md` — 业务规则规范（全中文，7 节）
  - `flyai-transit/app/models.py` — 所有 schema（22 个 Pydantic 模型）

## 2. S1 Review 后的关键变更（你必须知道的）

以下是 S1 产出后经过 review 迭代的重要变更，直接影响你的实现：

1. **行李判断从四级改为三级**：`BaggageDecision.judgment_level` 现在是 `Literal[1, 2, 3]`（不是 1-4）
   - 第 1 级 = 柜台确认 + 行李小票/回执（合并了原来的 1、2）
   - 第 2 级 = 票务结构 + 第三方接口（航司规则/IATA 协议）
   - 第 3 级 = 通用经验
   - 详见 SPEC.md 第 2 节

2. **时间压力阈值改为 MCT 动态计算**：不再是固定 45/90 分钟
   - 有 MCT 时：tight < MCT×1.0，normal = MCT×1.0~2.0，relaxed > MCT×2.0
   - 无 MCT 时：保守固定值 60/120 分钟（面向小白旅客，容错要大）
   - 详见 SPEC.md 第 1 节 §1.2

3. **所有业务模型继承 `SourcedModel`**：直接带 `source_type` / `source_url` / `fetched_at` 三个扁平字段（不是嵌套的 `source: SourceInfo`）

4. **新增 `AlternativeFlight` 模型**：延误应急（Mode B）的 `DelayPlan` 新增 `alternative_flights` 字段，当 verdict 为 unlikely/impossible 时必须推荐备选航班

5. **DOH 步行时间用官方数据**：哈马德机场官网有完整步行时间矩阵（见 SPEC.md §1.3），跨侧 A/B↔D/E 建议按 12 分钟估算

## 3. 你的任务
实现 `app/core/` 下五个模块，每个配 pytest 覆盖所有边界 case：

| 文件 | 功能 | 关键约束 |
|------|------|---------|
| `mct.py` | MCT 量化 | 时间压力用 MCT 动态阈值，无 MCT 时退化为 60/120 |
| `baggage.py` | 行李三级判断 | judgment_level 只有 1/2/3，每个判断标注 source_type |
| `visa.py` | 签证白名单 | **严禁 LLM 自由发挥**，未匹配一律返回 unknown |
| `delay.py` | Mode B 延误应急 | 输出必须含 mct/remaining/actual_need/verdict 四个量化字段 + alternative_flights |
| `compose.py` | 组装 TransitPlan | 含 `parse_gate_prefix()` 函数（DOH 登机口前缀→concourse） |

## 4. 不要做（anti-goals）
- 不要修改 `app/models.py` 或 `docs/SPEC.md`（它们是契约，需要改就先停下问用户）
- 不要实现 `app/fetchers/`（那是 S3 的工作）
- 不要 curate 机场知识（那是 S4 的工作）
- 不要写前端代码
- 不要跑真实的 HTTP 调用（测试全用 mock）

## 5. 输入 / 输出契约
**输入文件（必读）**：
- `flyai-transit/docs/SPEC.md` — 业务规则规范
- `flyai-transit/app/models.py` — 所有 schema
- `/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-skills-workspace/versions/v1.3/transit-navigator/SKILL.md` — v1.3 业务规则原文（参考细节）

**输出文件**：
- `flyai-transit/app/core/mct.py` — MCT 量化完整实现
- `flyai-transit/app/core/baggage.py` — 三级判断 + 规则/经验分层
- `flyai-transit/app/core/visa.py` — 白名单 + 兜底（严禁 LLM 自由发挥）
- `flyai-transit/app/core/delay.py` — Mode B 延误应急 + 备选航班推荐逻辑
- `flyai-transit/app/core/compose.py` — 组装 TransitPlan/DelayPlan + parse_gate_prefix()
- `flyai-transit/tests/test_mct.py`
- `flyai-transit/tests/test_baggage.py`
- `flyai-transit/tests/test_visa.py` — **必须包含 Shore Pass 回归 + DOH TWOV 条件回归**
- `flyai-transit/tests/test_delay.py` — 必须测试 alternative_flights 填充逻辑
- `flyai-transit/tests/test_compose.py` — 必须测试 parse_gate_prefix("C18")/"3-6"/None

## 6. 验收标准
- [ ] `cd flyai-transit && pytest tests/test_mct.py tests/test_baggage.py tests/test_visa.py tests/test_delay.py tests/test_compose.py -q` 零退出码
- [ ] `visa.py` 的任何输出都不允许包含 "Shore Pass" / "岸上许可" / "肯定可以过境免签" 等绝对化表述，test_visa.py 有对应回归断言
- [ ] `delay.py` 的输出必须包含 `mct_minutes, remaining_transit_minutes, actual_need_minutes, verdict` 四个量化字段
- [ ] `delay.py` 当 verdict 为 unlikely/impossible 时，`alternative_flights` 不为空列表
- [ ] `baggage.py` 的 judgment_level 只接受 1/2/3，传入 4 会报错
- [ ] `baggage.py` 的输出 source_type 字段正确标注（第 1/2 级=rule，第 3 级=experience）
- [ ] `mct.py` 时间压力计算用 MCT 动态阈值（有 MCT 时 ×1.0/×2.0，无 MCT 时 60/120）
- [ ] `compose.py` 的 `parse_gate_prefix("C18")` 返回 concourse="C", gate_number=18
- [ ] 每个模块测试覆盖率 ≥ 80%（pytest --cov）
- [ ] 没有碰 `app/fetchers/` 或 `app/knowledge/` 目录
