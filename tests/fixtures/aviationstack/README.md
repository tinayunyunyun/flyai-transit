# Aviationstack Golden Fixtures

由 flyai-transit 项目在 Phase 0 调研阶段（2026-04-10）采集，用于后续所有开发/测试/eval 的离线 mock 数据源。

## 来源
Aviationstack 免费版（100 次/月）对以下查询的真实返回：
- `dep_iata=DOH&limit=3` — 捕获 `qr570_scheduled.json`
- `flight_iata=QR123` — 捕获 `qr123_active.json` 和 `qr123_landed.json`

## 三种状态光谱

| Fixture | flight_status | 关键字段完整度 |
|---|---|---|
| `qr570_scheduled.json` | scheduled | gate 是范围值 `"3-6"`；delay/actual/live 全 null |
| `qr123_active.json` | active | gate=`"C18"`；delay=20；aircraft 和 live 完整（lat/lon/altitude/speed） |
| `qr123_landed.json` | landed | gate=`"B9"`；delay=19；actual 时间完整；live=null |

## 用法

S1 会话必须把这三个 JSON 原样复制到 `flyai-transit/tests/fixtures/aviationstack/` 目录，作为项目内的 golden fixture commit。

后续会话（S2-S6）所有需要调 Aviationstack 的地方默认读 fixture，`AVIATIONSTACK_USE_FIXTURE=1` 默认开启。

## 重要发现
- ✅ 免费版**实际包含** `live` 对象（lat/lon/altitude/speed/direction），文档未说明但实测返回
- ⚠️ DOH 的 `departure.terminal` 始终为 null（单航站楼机场没有 terminal 概念，用 gate 前缀字母映射 concourse 即可）
- ⚠️ `arrival.baggage` 覆盖率低（QR 在 MXP/DEL/JNB 都是 null）
- ⚠️ `airport.name` 字段过时（返回 "Doha International" 而非正确的 "Hamad International"）——使用时必须用 IATA code 而非 name
