# flyai-transit API Contract

Base URL: `http://localhost:8000`

---

## POST /v1/plan

Generate a complete transit plan (Mode A).

### Request

```json
{
  "inbound_flight": "QR123",
  "outbound_flight": "QR456",
  "transit_airport": "DOH",
  "flight_date": "2026-04-15",
  "nationality": "CN",
  "has_checked_baggage": true,
  "baggage_tag_destination": "MXP",
  "separate_ticket": false,
  "is_codeshare": false
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `inbound_flight` | string | Yes | IATA flight code (e.g. "QR123") |
| `outbound_flight` | string | Yes | IATA flight code (e.g. "QR456") |
| `transit_airport` | string | Yes | IATA airport code (e.g. "DOH") |
| `flight_date` | string | No | YYYY-MM-DD, defaults to today |
| `nationality` | string | No | ISO country code for visa check |
| `has_checked_baggage` | bool | No | Whether carrying checked bags |
| `baggage_tag_destination` | string | No | Final destination on baggage tag |
| `separate_ticket` | bool | No | Whether on separate bookings |
| `is_codeshare` | bool | No | Whether connection is codeshare |

### Response — `TransitPlan`

```json
{
  "plan_id": "doh-20260415-qr123-qr456",
  "created_at": "2026-04-15T10:00:00Z",
  "expires_at": "2026-04-16T10:00:00Z",
  "source_type": "rule",
  "source_url": null,
  "fetched_at": "2026-04-15T10:00:00Z",
  "transit_airport": {
    "iata": "DOH",
    "name": "哈马德国际机场",
    "name_en": "Hamad International Airport",
    "has_single_terminal": true,
    "concourses": ["A", "B", "C", "D", "E"],
    "mct_international_minutes": 60,
    "baggage_note": "卡塔尔哈马德机场为单航站楼设计，转机无需入境",
    "source_type": "rule",
    "source_url": "https://dohahamadairport.com/",
    "fetched_at": "2026-04-10T00:00:00Z"
  },
  "inbound_flight": {
    "flight_iata": "QR123",
    "airline_iata": "QR",
    "airline_name": "Qatar Airways",
    "departure_iata": "DOH",
    "arrival_iata": "MXP",
    "departure_gate": "C18",
    "status": "active",
    "delay_minutes": 20,
    "source_type": "rule",
    "source_url": "https://aviationstack.com",
    "fetched_at": "2026-04-15T10:00:00Z"
  },
  "outbound_flight": {
    "flight_iata": "QR456",
    "airline_iata": "QR",
    "departure_iata": "DOH",
    "arrival_iata": "LHR",
    "departure_gate": "B12",
    "status": "scheduled",
    "source_type": "rule",
    "source_url": "https://aviationstack.com",
    "fetched_at": "2026-04-15T10:00:00Z"
  },
  "transit_duration_minutes": 180,
  "immigration": {
    "required": false,
    "reason": "DOH 哈马德机场转机无需入境，设有 airside 转机通道",
    "source_type": "rule",
    "source_url": "https://dohahamadairport.com/airport-guide/at-the-airport/connections",
    "fetched_at": "2026-04-10T00:00:00Z"
  },
  "baggage_decision": {
    "verdict": "likely_through",
    "reason": "行李小票终点为 MXP（最终目的地），同航司 (QR) 联程票",
    "judgment_level": 1,
    "how_to_confirm": "查看行李小票上的最终三字码是否为 MXP",
    "tag_destination": "MXP",
    "is_interline": false,
    "source_type": "rule",
    "source_url": null,
    "fetched_at": null
  },
  "visa_check": {
    "verdict": "twov_eligible",
    "summary": "中国护照持有人可享 96 小时卡塔尔过境免签",
    "conditions": ["持有效护照", "持已确认的续程机票", "停留不超过 96 小时"],
    "confidence": "medium",
    "disclaimer": "请以航司柜台/机场官方/出入境管理部门为准",
    "source_type": "rule",
    "source_url": "https://www.moi.gov.qa/",
    "fetched_at": "2026-04-01T00:00:00Z"
  },
  "needs_terminal_change": false,
  "time_pressure": "normal",
  "mct": {
    "mct_minutes": 60,
    "actual_need_minutes": 55,
    "transit_duration_minutes": 180,
    "buffer_minutes": 125,
    "time_pressure": "relaxed",
    "source_type": "rule",
    "source_url": "https://dohahamadairport.com/",
    "fetched_at": "2026-04-10T00:00:00Z"
  },
  "steps": [
    {
      "step_number": 1,
      "title": "下机后跟随 Transfer / Connections 标识",
      "description": "从 Concourse C 下机后，跟随头顶指示牌前往转机安检",
      "estimated_minutes": 5,
      "follow_signs": "Transfer / Connections",
      "common_mistake": "不要误走 Arrivals / Immigration 方向",
      "needs": ["护照", "后段登机牌"],
      "source_type": "rule",
      "source_url": null,
      "fetched_at": null
    }
  ],
  "queues": [
    {
      "checkpoint": "security",
      "level": "medium",
      "wait_minutes": 15,
      "signal_type": "flightqueue",
      "summary": "安检预计等待约 15 分钟",
      "source_type": "rule",
      "source_url": "https://flightqueue.com/airport/DOH",
      "fetched_at": "2026-04-15T10:00:00Z"
    }
  ],
  "concourse_mapping": {
    "gate": "C18",
    "concourse": "C",
    "gate_number": 18,
    "is_range": false
  },
  "cards": [
    {"card_type": "conclusion", "title": "一句话结论", "visible": true, "data": {}},
    {"card_type": "step_flow", "title": "分步转机指引", "visible": true, "data": {}},
    {"card_type": "airport_map", "title": "航站楼地图", "visible": true, "data": {}},
    {"card_type": "queue", "title": "排队情况", "visible": true, "data": {}},
    {"card_type": "time_budget", "title": "时间预算", "visible": true, "data": {}},
    {"card_type": "baggage", "title": "行李重托运", "visible": true, "data": {}},
    {"card_type": "offline_pack", "title": "离线信息包", "visible": true, "data": {}}
  ],
  "airline_hotline": "+974 4023 0000",
  "airport_info_desk": "到达厅问讯台 / 转机安检旁服务台",
  "free_wifi": "HIA Free WiFi (无限制)",
  "share_url": "https://transit.fly.ai/plan/doh-20260415-qr123-qr456"
}
```

---

## POST /v1/delay

Generate a delay emergency plan (Mode B).

### Request

```json
{
  "inbound_flight": "QR123",
  "outbound_flight": "QR456",
  "transit_airport": "DOH",
  "delay_minutes": 45,
  "flight_date": "2026-04-15",
  "nationality": "CN"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `inbound_flight` | string | Yes | IATA flight code |
| `outbound_flight` | string | Yes | IATA flight code |
| `transit_airport` | string | Yes | IATA airport code |
| `delay_minutes` | int | Yes | Current delay in minutes |
| `flight_date` | string | No | YYYY-MM-DD |
| `nationality` | string | No | For visa check |

### Response — `DelayPlan`

```json
{
  "plan_id": "delay-doh-20260415-qr123",
  "created_at": "2026-04-15T10:00:00Z",
  "expires_at": "2026-04-16T10:00:00Z",
  "source_type": "rule",
  "source_url": null,
  "fetched_at": "2026-04-15T10:00:00Z",
  "transit_airport": {
    "iata": "DOH",
    "name": "哈马德国际机场",
    "source_type": "rule",
    "source_url": "https://dohahamadairport.com/",
    "fetched_at": "2026-04-10T00:00:00Z"
  },
  "inbound_flight": {
    "flight_iata": "QR123",
    "airline_iata": "QR",
    "departure_iata": "DOH",
    "arrival_iata": "MXP",
    "delay_minutes": 45,
    "status": "active",
    "source_type": "rule",
    "source_url": "https://aviationstack.com",
    "fetched_at": "2026-04-15T10:00:00Z"
  },
  "outbound_flight": {
    "flight_iata": "QR456",
    "airline_iata": "QR",
    "departure_iata": "DOH",
    "arrival_iata": "LHR",
    "source_type": "rule",
    "source_url": "https://aviationstack.com",
    "fetched_at": "2026-04-15T10:00:00Z"
  },
  "delay_minutes": 45,
  "original_transit_minutes": 180,
  "remaining_transit_minutes": 135,
  "verdict": "can_make_it",
  "mct_minutes": 60,
  "actual_need_minutes": 55,
  "rush_steps": [
    {
      "step_number": 1,
      "title": "请求机组优先下机",
      "description": "落地前告知乘务员你有紧张的转机，请求靠前座位先下",
      "estimated_minutes": 3,
      "source_type": "experience",
      "source_url": null,
      "fetched_at": null
    }
  ],
  "alternative_flights": [
    {
      "flight_iata": "QR789",
      "airline_name": "Qatar Airways",
      "scheduled_departure": "2026-04-15T14:30:00Z",
      "scheduled_arrival": "2026-04-15T20:15:00Z",
      "gate": null,
      "same_airline": true,
      "rebooking_note": "联程票可联系卡塔尔航空柜台免费改签",
      "source_type": "rule",
      "source_url": "https://aviationstack.com",
      "fetched_at": "2026-04-15T10:00:00Z"
    }
  ],
  "live_position": {
    "latitude": 31.1145,
    "longitude": 30.1739,
    "altitude": 12192,
    "speed_horizontal": 788.952,
    "is_ground": false
  },
  "cards": [
    {"card_type": "delay_emergency", "title": "延误应急", "visible": true, "data": {}},
    {"card_type": "time_budget", "title": "时间预算", "visible": true, "data": {}}
  ],
  "share_url": "https://transit.fly.ai/plan/delay-doh-20260415-qr123"
}
```

---

## GET /plan/{plan_id}

Retrieve a previously generated plan by ID. Plans expire after 24 hours.

### Response

Returns either `TransitPlan` or `DelayPlan` depending on the plan type.

### Errors

| Status | Body | Meaning |
|--------|------|---------|
| 404 | `{"detail": "Plan not found or expired"}` | Plan ID doesn't exist or has expired |

---

## POST /v1/baggage

Standalone baggage re-check judgment (without generating a full plan).

### Request

```json
{
  "inbound_flight": "QR123",
  "outbound_flight": "QR456",
  "transit_airport": "DOH",
  "baggage_tag_destination": "LHR",
  "separate_ticket": false,
  "is_codeshare": false
}
```

### Response — `BaggageDecision`

```json
{
  "verdict": "likely_through",
  "reason": "同航司联程票，行李小票终点为最终目的地 LHR",
  "judgment_level": 1,
  "how_to_confirm": "查看行李小票上最后一个三字码是否为 LHR",
  "tag_destination": "LHR",
  "is_interline": false,
  "is_codeshare": false,
  "source_type": "rule",
  "source_url": null,
  "fetched_at": null
}
```

---

## GET /health

Health check endpoint.

### Response

```json
{"status": "ok", "version": "0.1.0"}
```
