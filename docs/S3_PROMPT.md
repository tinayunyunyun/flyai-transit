# S3 — Fetchers + Cache + v1.3 脚本迁移

## 1. 项目背景
`flyai-transit` 的数据源层。需要接入 Aviationstack 实时航班状态，迁移 v1.3 的抓取脚本到独立函数，加 cache 层。
- 技术栈：Python 3.11+ / httpx / diskcache / pytest
- 仓库根目录：`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/`
- 关键目录：`app/fetchers/` 是你的唯一工作目录
- **必须先读的文件**：
  - `flyai-transit/app/models.py` — 输出 schema（特别注意 FlightStatus / AviationstackResponse / AlternativeFlight）
  - `flyai-transit/docs/API.md` — 数据契约
  - `flyai-transit/docs/SPEC.md` 第 7 节 — Aviationstack 集成注意事项

## 2. S1 Review 后的关键变更（你必须知道的）

1. **所有业务模型继承 `SourcedModel`**：返回的数据应设置 `source_type="rule"` + `source_url` + `fetched_at`，不是嵌套的 `source: SourceInfo`

2. **新增 `AlternativeFlight` 模型**：`app/fetchers/aviationstack.py` 需要支持查询同日同目的地的后续航班（供 Mode B 延误应急的备选航班推荐使用）

3. **DOH 的 departure.terminal 始终为 null**：这不是 bug，是单航站楼机场特性。代码不应把 terminal=null 当异常处理

4. **三层配额防护是硬约束**：
   - `AVIATIONSTACK_USE_FIXTURE=1`（默认 ON）→ 读 `tests/fixtures/` 下的 golden JSON
   - `@cached(ttl=600)` 磁盘缓存
   - `MAX_CALLS_PER_DAY=5` 硬上限 → `QuotaExceededError`

## 3. 你的任务
实现 `app/fetchers/` 下四个模块，每个 fetcher 必须带单测（用 httpx MockTransport）：

| 文件 | 功能 | 关键约束 |
|------|------|---------|
| `aviationstack.py` | 实时航班状态 + 备选航班查询 | 三层防护（fixture→cache→API→cache fallback），含 `fetch_flight_status()` 和 `fetch_alternative_flights()` |
| `airport_maps.py` | ifly.com 航站楼图 | 从 v1.3 迁移，支持 DOH/NRT/HKG 等 |
| `queues.py` | flightqueue.com 排队数据 | 从 v1.3 迁移，代理判断标注 signal_type |
| `cache.py` | TTL 磁盘缓存 | 装饰器 `@cached(ttl=600)`，支持过期缓存兜底 |

## 4. 不要做（anti-goals）
- 不要修改 `app/models.py` 或 `docs/API.md`
- 不要实现 `app/core/`（那是 S2 的工作）
- 不要真的消耗 Aviationstack 的免费额度做测试（全用 mock / fixture）
- 不要 curate 机场知识
- 不要写前端代码

## 5. 输入 / 输出契约
**输入文件（必读）**：
- `flyai-transit/app/models.py` — 输出 schema
- `flyai-transit/docs/API.md` — 数据结构要求
- `flyai-transit/tests/fixtures/aviationstack/` — 三个 golden fixture（scheduled/active/landed）+ README
- `/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-skills-workspace/versions/v1.3/transit-navigator/scripts/fetch_transit_context.py` — 旧抓取脚本，函数级迁移
- `/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-skills-workspace/versions/v1.3/transit-navigator/references/airport_registry.json` — 机场注册表

**输出文件**：
- `flyai-transit/app/fetchers/aviationstack.py` — 含 `fetch_flight_status(flight_iata, date)` + `fetch_alternative_flights(airport, destination, date)`
- `flyai-transit/app/fetchers/airport_maps.py` — 从 v1.3 迁移 ifly.com 抓取函数
- `flyai-transit/app/fetchers/queues.py` — 从 v1.3 迁移 flightqueue.com 抓取函数 + 航班密度代理
- `flyai-transit/app/fetchers/cache.py` — TTL 磁盘 cache + `@cached(ttl=600)` 装饰器
- `flyai-transit/app/knowledge/airport_registry.json` — 从 v1.3 直接迁移
- `flyai-transit/tests/test_aviationstack.py` — 用 httpx MockTransport mock 所有响应
- `flyai-transit/tests/test_airport_maps.py`
- `flyai-transit/tests/test_queues.py`
- `flyai-transit/tests/test_cache.py`
- `flyai-transit/docs/DATA_SOURCES.md` — 每个源的频率、降级链、成本

## 6. 验收标准
- [ ] `cd flyai-transit && pytest tests/test_aviationstack.py tests/test_airport_maps.py tests/test_queues.py tests/test_cache.py -q` 零退出码
- [ ] 测试全程不发出真实 HTTP 请求（用 MockTransport 验证）
- [ ] `aviationstack.py` 超额返回 429 时自动降级读 cache，cache miss 后抛 `QuotaExceededError`
- [ ] `aviationstack.py` 的 `AVIATIONSTACK_USE_FIXTURE=1` 模式能正确读取三个 golden fixture
- [ ] `fetch_alternative_flights()` 返回 `list[AlternativeFlight]`，优先同航司
- [ ] `airport_maps.py` 支持至少 DOH / NRT / HKG 三个机场的 URL 构造
- [ ] `docs/DATA_SOURCES.md` 包含每个源的 rate limit / cache TTL / 降级链
- [ ] 没有碰 `app/core/` 或 `app/knowledge/airports/` 目录
