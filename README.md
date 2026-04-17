# flyai-transit

International airport transit smart guide — **honest, visual, shareable**.

> "给首次出境、即将转机的中国旅客，一个诚实 + 可视 + 可分享的中转行动方案。"

## Architecture

```
flyai-transit/
├── app/                    Python application
│   ├── models.py           Pydantic v2 schemas (contract source of truth)
│   ├── api.py              FastAPI endpoints
│   ├── core/               Business rules (MCT / baggage / visa / delay / compose)
│   ├── fetchers/           Data sources (Aviationstack / ifly / flightqueue / cache)
│   └── knowledge/          Curated knowledge (airports / visa whitelist / experiences)
├── cli/                    Python CLI (pipx installable)
├── web/share/              Next.js 14 share page (7+1 cards + Framer Motion)
├── tests/                  pytest tests + golden fixtures
├── docs/                   API.md / CLI.md / SPEC.md contracts
├── skills/                 Claude Code skill wrapper
└── evals/                  Evaluation scenarios
```

## Key Concepts

- **Data source layering**: 🟢 Rule (official/API) → 🟡 Experience (curated traveler reports) → ⚪ Unknown (ask staff)
- **Flat module stacking**: 7+1 card types rendered vertically, each sourced and badged
- **Phase 1 extreme airport**: DOH (Hamad International) — single terminal + 5 concourses
- **Phase 1 basic airports**: NRT / ICN / HKG / SIN

## Quick Start

```bash
# Install dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -q

# Start API server
uvicorn app.api:app --reload

# Use CLI
flyai-transit plan --in QR123 --out QR570 --via DOH
```

## Data Sources

| Source | Coverage | Phase 1 |
|--------|---------|---------|
| Aviationstack | Flight status, gate, delay, live position | 100 calls/month free |
| ifly.com | Terminal maps for 375+ airports | No API key needed |
| flightqueue.com | Queue estimates for 8000+ airports | No API key needed |
| Curated knowledge | Airport-specific rules + traveler experiences | Manual curation |
| visa_whitelist.json | Visa/TWOV rules with official sources | Manual + quarterly review |

## Documentation

- [API Contract](docs/API.md) — endpoint schemas and examples
- [CLI Reference](docs/CLI.md) — command signatures and output templates
- [Business Rules](docs/SPEC.md) — MCT / baggage / visa / delay / DOH mapping
