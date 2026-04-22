# flyai-transit CLI Reference

Install: `pipx install flyai-transit` or `pip install -e .`

All commands output JSON to stdout. Use `| jq` for pretty-printing.

---

## flyai-transit plan

Generate a transit plan (Mode A).

```bash
flyai-transit plan \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --date 2026-04-15 \
  --nationality CN \
  --baggage-tag-dest MXP \
  --separate-ticket false
```

### Parameters

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `--in` | string | Yes | — | Inbound flight IATA code |
| `--out` | string | Yes | — | Outbound flight IATA code |
| `--via` | string | Yes | — | Transit airport IATA code |
| `--date` | string | No | today | Flight date (YYYY-MM-DD) |
| `--nationality` | string | No | — | Nationality for visa check (ISO code) |
| `--has-baggage` | bool | No | true | Whether carrying checked bags |
| `--baggage-tag-dest` | string | No | — | Final destination on baggage tag |
| `--separate-ticket` | bool | No | false | Whether on separate bookings |
| `--codeshare` | bool | No | false | Whether connection is codeshare |
| `--json` | flag | No | — | Force JSON output (default) |
| `--verbose` | flag | No | — | Include debug info in output |

### Output Example

```json
{
  "plan_id": "doh-20260415-qr123-qr456",
  "share_url": "http://127.0.0.1:3847/plan/doh-20260415-qr123-qr456",
  "source_type": "rule",
  "time_pressure": "relaxed",
  "transit_duration_minutes": 180,
  "mct": {
    "mct_minutes": 60,
    "actual_need_minutes": 55,
    "buffer_minutes": 125,
    "time_pressure": "relaxed",
    "source_type": "rule"
  },
  "immigration": {
    "required": false,
    "reason": "DOH 转机无需入境",
    "source_type": "rule"
  },
  "baggage_decision": {
    "verdict": "likely_through",
    "judgment_level": 1,
    "reason": "行李小票终点为 MXP",
    "source_type": "rule"
  },
  "visa_check": {
    "verdict": "twov_eligible",
    "conditions": ["持有效护照", "持已确认续程机票", "停留≤96h"],
    "disclaimer": "请以航司柜台/机场官方为准",
    "source_type": "rule"
  },
  "steps": [
    {"step_number": 1, "title": "下机后跟随 Transfer 标识", "estimated_minutes": 5, "source_type": "rule"},
    {"step_number": 2, "title": "通过转机安检", "estimated_minutes": 15, "source_type": "experience"},
    {"step_number": 3, "title": "前往 Concourse B Gate 12", "estimated_minutes": 10, "source_type": "rule"}
  ],
  "cards": ["conclusion", "step_flow", "airport_map", "queue", "time_budget", "baggage", "offline_pack"]
}
```

---

## flyai-transit delay

Generate a delay emergency plan (Mode B).

```bash
flyai-transit delay \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --delay 45 \
  --date 2026-04-15 \
  --nationality CN
```

### Parameters

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `--in` | string | Yes | — | Inbound flight IATA code |
| `--out` | string | Yes | — | Outbound flight IATA code |
| `--via` | string | Yes | — | Transit airport IATA code |
| `--delay` | int | Yes | — | Current delay in minutes |
| `--date` | string | No | today | Flight date (YYYY-MM-DD) |
| `--nationality` | string | No | — | Nationality for visa check |

### Output Example

```json
{
  "plan_id": "delay-doh-20260415-qr123",
  "share_url": "http://127.0.0.1:3847/plan/delay-doh-20260415-qr123",
  "source_type": "rule",
  "verdict": "can_make_it",
  "delay_minutes": 45,
  "original_transit_minutes": 180,
  "remaining_transit_minutes": 135,
  "mct_minutes": 60,
  "actual_need_minutes": 55,
  "rush_steps": [
    {"step_number": 1, "title": "请求机组优先下机", "estimated_minutes": 3, "source_type": "experience"},
    {"step_number": 2, "title": "直奔转机安检", "estimated_minutes": 10, "source_type": "rule"},
    {"step_number": 3, "title": "快步前往登机口", "estimated_minutes": 10, "source_type": "rule"}
  ],
  "alternative_flights": [
    {
      "flight_iata": "QR789",
      "airline_name": "Qatar Airways",
      "scheduled_departure": "2026-04-15T14:30:00Z",
      "same_airline": true,
      "rebooking_note": "联程票可免费改签",
      "source_type": "rule"
    }
  ],
  "live_position": {
    "latitude": 31.1145,
    "longitude": 30.1739,
    "altitude": 12192,
    "speed_horizontal": 788.952
  }
}
```

---

## flyai-transit baggage

Standalone baggage re-check judgment.

```bash
flyai-transit baggage \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --tag-dest LHR \
  --separate-ticket false
```

### Parameters

| Flag | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `--in` | string | Yes | — | Inbound flight IATA code |
| `--out` | string | Yes | — | Outbound flight IATA code |
| `--via` | string | Yes | — | Transit airport IATA code |
| `--tag-dest` | string | No | — | Final destination on baggage tag |
| `--separate-ticket` | bool | No | false | Whether on separate bookings |
| `--codeshare` | bool | No | false | Whether codeshare |

### Output Example

```json
{
  "verdict": "likely_through",
  "reason": "同航司联程票，行李小票终点为最终目的地 LHR",
  "judgment_level": 1,
  "how_to_confirm": "查看行李小票上最后一个三字码是否为 LHR",
  "source_type": "rule",
  "source_url": null,
  "fetched_at": null
}
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `AVIATIONSTACK_API_KEY` | — | API key for Aviationstack |
| `AVIATIONSTACK_USE_FIXTURE` | `1` | Use golden fixtures instead of real API |
| `AVIATIONSTACK_MAX_CALLS_PER_DAY` | `20` | Daily hard limit for Aviationstack API calls |
| `FLYAI_SHARE_BASE_URL` | `http://127.0.0.1:3847` | Base URL used for `share_url` generation |
| `FLYAI_UNLOCK_CODE` | — | Invite code (alternative to `--unlock`) |
| `FLYAI_TRANSIT_API_URL` | `http://localhost:8000` | Backend API URL for CLI |
