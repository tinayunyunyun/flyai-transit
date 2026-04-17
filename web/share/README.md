# flyai-transit Share Page

> **S5 deliverable** — Next.js 14 + TypeScript + Tailwind + Framer Motion

## Quick Start

```bash
cd web/share
pnpm install
pnpm dev
```

Open `http://localhost:3000/plan/doh-demo` (Mode A, normal transit)
or `http://localhost:3000/plan/doh-delay-demo` (Mode B, delay emergency).

## Build

```bash
pnpm build   # zero-exit code required
```

## Pages

| Route | Description |
|-------|-------------|
| `/plan/doh-demo` | Mode A — 7-card transit plan (DOH example) |
| `/plan/doh-delay-demo` | Mode B — Delay emergency with alternative flights |

## Cards

| Card | Component | Key Animation |
|------|-----------|---------------|
| 结论卡 | `ConclusionCard` | stagger fade-up + time pressure pulse |
| 分步动线卡 | `StepFlowCard` | SVG dashed-path draw animation |
| 航站楼地图卡 | `AirportMapCard` | SVG path draw + static schematic |
| 排队情况卡 | `QueueCard` | count-up numbers + bar fill |
| 时间预算卡 | `TimeBudgetCard` | horizontal bar fill animation |
| 行李直挂判断卡 | `BaggageCard` | accordion expand/collapse |
| 离线信息卡 | `OfflinePackCard` | hover lift + one-click copy |
| 延误应急卡 | `DelayEmergencyCard` | red pulse + real countdown + alternative flights |

## Shared Components

- `SourceBadge` — three-state badge (🟢 rule / 🟡 experience / ⚪ unknown), reads flat `source_type`
- `ShareButton` — html2canvas screenshot + copy link
- `AlternativeFlightList` — alternative flights with same-airline highlight

## Mock Fixtures

- `mocks/plan_doh.json` — `TransitPlan` (Mode A, DOH, PVG→DOH→LHR)
- `mocks/plan_doh_delay.json` — `DelayPlan` (Mode B, 75min delay, 3 alternative flights)

## Design Decisions

- **Light theme only** — warm cream `#FAFAF8` background, white cards
- **Responsive** — 1 col mobile / 2 col tablet / mixed desktop
- **prefers-reduced-motion** — all animations disabled via `useReducedMotion()` from Framer Motion
- **No real API calls** — all data from mock JSON fixtures
- **Flat source_type** — `SourceBadge` reads top-level `source_type`, not nested object
- **Baggage judgment_level** — 3 levels (1=rule, 2=experience, 3=estimate)
