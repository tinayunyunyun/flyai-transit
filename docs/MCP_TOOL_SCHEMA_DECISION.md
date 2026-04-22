# MCP Tool Schema Decision — FlyAI Transit v0.2.0

**Owner**: FlyAI Transit  
**Created**: 2026-04-19 (Phase 1.5)  
**Consumed by**: Session 2 (`mcp_server.py` implementation)

This document locks the `required` / `default` strategy for the 4 key fields that Session 2 will
expose in the MCP tool schema. AI clients (Claude Desktop, Cursor, Codex, Gemini CLI, etc.) use
this schema to decide **which parameters to ask the user for** before calling the tool.

---

## Decision Table

| Field | Type | Strategy | MCP Behavior |
|---|---|---|---|
| `final_destination` | `str` | **required** | AI **must** ask user before calling tool — free API never returns future schedule, so this can't be inferred |
| `nationality` | `str` | `default="CN"` | AI confirms with user ("按中国护照判断，对吗？") but can skip if user confirms or context is clear |
| `same_pnr` | `bool` | `default=True` | Same booking is most common; AI assumes true and mentions it, user corrects if wrong |
| `has_checked_baggage` | `bool` | `default=True` | Most travelers check bags for long-haul; AI assumes true |
| `baggage_tag_destination` | `str \| None` | optional | Only available after check-in; AI does not ask, backend infers from `final_destination` |

---

## Rationale

### `final_destination` → required

Aviationstack free tier does not return future scheduled flights — `arrival_iata` comes back null
for any flight > ~2 hours in the future. Without the final destination, the hero section shows
"上海飞?" and the baggage direct-tag check cannot be performed. The backend has a `route_lookup.json`
fallback (~150 routes) but it may not cover every flight number.

**Consequence**: MCP AI clients MUST ask the user for `final_destination` before calling
`transit_plan`. With `required: true` in the JSON Schema, all conformant MCP clients will
automatically prompt the user. This is the single most important field.

### `nationality` → `default="CN"`

The primary user base for this tool is Chinese travelers (Simplified Chinese UI, China-focused
domestic routes in `route_lookup.json`, visa white-list built around CN passport). Setting
`default="CN"` means the AI doesn't need to ask in most cases — it states the assumption and
the user corrects if wrong.

### `same_pnr` → `default=True`

When a traveler books a connecting itinerary, they typically get one PNR from the airline or OTA.
Separate tickets are the exception. Assuming same PNR produces the optimistic (and correct) baggage
verdict more often.

### `has_checked_baggage` → `default=True`

Long-haul international travelers (the core use case: China ↔ Europe/Americas via Gulf hubs) almost
always check bags. Assuming `True` causes the correct "re-check required / through-check" path to
run. If the user is carry-on only, they should say so — but it's a rarer case.

### `baggage_tag_destination` → optional

This is the IATA code printed on the paper baggage tag at check-in. It's only known after the
traveler is at the airport and has checked in. Pre-trip planning (the main use case) cannot supply
this. The backend falls back to `final_destination` for the direct-tag check.

---

## Session 2 Implementation Notes

> **S8 update (Phase 3c-B)**: parameter names were aligned to match CLI/API Pydantic field names
> exactly. `inbound` → `inbound_flight`, `outbound` → `outbound_flight`, `via` → `transit_airport`.

```python
# mcp_server.py — tool schema as implemented (strict per this document)

@mcp_tool
def transit_plan(
    inbound_flight: str,           # required — e.g. "QR871"
    outbound_flight: str,          # required — e.g. "QR015"
    transit_airport: str,          # required — e.g. "DOH"
    final_destination: str,        # required — free API won't fill this
    nationality: str = "CN",
    same_pnr: bool = True,
    has_checked_baggage: bool = True,
    baggage_tag_destination: str | None = None,
    flight_date: str | None = None,
) -> TransitPlan:
    """Generate a complete airport transit plan.

    ⚠ final_destination is required: the free Aviationstack tier does not return
    future flight schedules, so the destination must be confirmed by the user or AI.
    """
    ...
```

The JSON Schema emitted by the `mcp` SDK will mark `final_destination` as required (no default),
which causes conformant AI clients to automatically ask the user:
> "What is your final destination airport? (e.g. LHR for London Heathrow)"

The other three fields will appear with their defaults in the schema description, so the AI
can mention them and let the user confirm or override.

---

## Versioning

If `route_lookup.json` coverage improves significantly (> 500 routes, covering all major airline
networks), `final_destination` could be downgraded to `default=None` with a note that the backend
will attempt inference. For now (v0.2.0), keep it `required`.
