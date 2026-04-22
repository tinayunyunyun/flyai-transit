# flyai-transit Data Sources

> 每个数据源的频率限制、缓存策略、降级链和成本说明。

---

## 1. Aviationstack — 实时航班状态

| 属性 | 值 |
|------|-----|
| 端点 | `https://api.aviationstack.com/v1/flights` |
| 免费额度 | 100 次 / 月 |
| 用途 | `fetch_flight_status()`、`fetch_alternative_flights()` |
| 实现模块 | `app/fetchers/aviationstack.py` |

### 三层配额防护

| 层级 | 机制 | 说明 |
|------|------|------|
| 1（最优先）| `AVIATIONSTACK_USE_FIXTURE=1` | 读 `tests/fixtures/aviationstack/` 中的 golden JSON，零 API 消耗；开发/测试环境默认开启 |
| 2 | `@cached(ttl=600, grace_ttl=3600)` 磁盘缓存 | 同一查询 10 分钟内只调用一次 API；进程重启后缓存依然有效（diskcache） |
| 3 | `MAX_CALLS_PER_DAY=20` 硬上限 | 超额时抛 `QuotaExceededError`；若有过期缓存（grace TTL 1 小时）则优先兜底 |

### 降级链

```
AVIATIONSTACK_USE_FIXTURE=1 → 读 fixture 文件（零消耗）
    ↓（fixture 未找到时）
diskcache 新鲜缓存（TTL 600s）
    ↓（缓存未命中）
API 调用（检查 MAX_CALLS_PER_DAY）
    ↓（API 返回 429 或配额耗尽）
diskcache grace 缓存（TTL 3600s，返回旧数据）
    ↓（grace 缓存也缺失）
QuotaExceededError（上层决定是否降级到经验数据）
```

### 已知怪癖（Phase 0 实测）

| 问题 | 影响 | 处理方式 |
|------|------|---------|
| DOH `departure.terminal = null` | 单航站楼，无 terminal 概念 | 正常情况，代码不报错；使用 gate 前缀映射 concourse |
| `arrival.baggage` 覆盖率低 | 无行李转盘号 | 省略该字段，不猜测 |
| `airport.name` 过时（如"Doha International"） | 显示错误名称 | 始终以 IATA code 为主键 |
| `gate` 可能是范围值 `"3-6"` | 无法确定精确 concourse | `ConcourseMapping(is_range=True)` |
| 免费版包含 `live` 对象 | 意外的 Mode B 加分项 | `flight_status=="active"` 时使用 |

---

## 2. ifly.com — 航站楼地图

| 属性 | 值 |
|------|-----|
| URL 模板 | `https://www.ifly.com/airports/{slug}-airport/terminal-map` |
| 覆盖范围 | 375+ 个机场，无需 API Key |
| 用途 | `fetch_terminal_maps()` Layer 1 |
| 实现模块 | `app/fetchers/airport_maps.py` |
| Rate Limit | 无明确限制（公开 HTML 页面） |
| Cache TTL | 86400s（24 小时，地图很少变化） |

### 降级链

```
ifly.com terminal-map 页面（解析 <img> 标签）
    ↓（HTTP 失败 / 无 terminal/map 关键词图片）
airport_registry.json 中的 official_map URL
    ↓（官方 URL 也失败或无图片）
URL-only fallback（inline_available=False，前端显示"点击查看地图"）
```

### slug 映射

已验证 19 个重点机场的 ifly.com slug（见 `_IFLY_SLUGS` in `airport_maps.py`）。未收录机场自动回退到 `ifly.com/airports/{code}/terminal-map` 格式。

---

## 3. flightqueue.com — 排队等待估算

| 属性 | 值 |
|------|-----|
| URL 模板 | `https://flightqueue.com/airport/{code}` |
| 覆盖范围 | 8000+ 个机场，聚合估算 |
| 用途 | `fetch_queue_data()` Source 1 |
| 实现模块 | `app/fetchers/queues.py` |
| Rate Limit | 无明确限制（公开 HTML 页面） |
| Cache TTL | 300s（5 分钟，排队数据时效性较高） |
| signal_type | `"flightqueue"` |
| source_type | `SourceType.RULE`（实时聚合数据） |

### 降级链

```
flightqueue.com/{code}（解析 security/immigration/baggage_claim 段落）
    ↓（HTTP 失败 / HTML 中无结构化数据）
airport_registry.json 中的 wait_time_security / wait_time_immigration
    ↓（官方等待时间页也失败）
flightradar24 航班密度代理（flight count → low/medium/high）
    ↓（代理也无法解析）
返回空列表 []（调用方用 unknown 兜底）
```

### 注意事项

- **代理（proxy）数据严禁标注为 "official"**：`signal_type="proxy"` + `source_type=SourceType.EXPERIENCE`
- 仅报告有数据的 checkpoint（security / immigration / baggage_claim），缺失的不填充默认值
- DOH 为单航站楼，无 terminal 区分，直接按机场代码查询

---

## 4. 官方机场网站 — 等待时间 / 地图

| 属性 | 值 |
|------|-----|
| 来源 | `app/knowledge/airport_registry.json` 中 `wait_time_security`、`wait_time_immigration`、`official_map` 字段 |
| 覆盖范围 | NRT / HND / HKG / SIN / ICN 等 Tier 1 机场 |
| Cache TTL | 地图 86400s；等待时间 300s |
| signal_type | `"official"` |
| source_type | `SourceType.RULE` |

---

## 5. 磁盘缓存（diskcache）

| 属性 | 值 |
|------|-----|
| 实现模块 | `app/fetchers/cache.py` |
| 后端 | [diskcache](https://grantjenks.com/docs/diskcache/)，存储于 `.cache/flyai-transit/` |
| 新鲜 TTL（fresh） | 各数据源配置（航班 600s，排队 300s，地图 86400s） |
| 过期兜底 TTL（grace） | 3600s（上游故障时返回最多 1 小时前的旧数据） |
| 进程重启 | 缓存持久化，重启后依然有效 |
| 缓存键 | `{module}.{function}:{args!r}:{filtered_kwargs!r}`；排除 `client` 和 `_*` 参数 |

### 统计监控

`get_cache_stats()` 返回 `hits / misses / errors / total_keys / cache_dir`，用于日志和监控。

---

## 成本与配额汇总

| 数据源 | 免费额度 | Phase 1 预算 | 策略 |
|--------|---------|------------|------|
| Aviationstack | 100 次/月 | ≤20 次/天 | `FIXTURE=1` 默认 + `MAX_CALLS_PER_DAY=20` |
| ifly.com | 无限制（公开页面） | 按需 | 24h cache |
| flightqueue.com | 无限制（公开页面） | 按需 | 5min cache |
| 官方机场页面 | 无限制（公开页面） | 按需 | 5-1440min cache |
| flightradar24（代理） | 无限制（公开页面） | 仅兜底 | 5min cache |
