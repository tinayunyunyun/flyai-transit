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
- **Phase 1 covered hubs (5)**: **DOH / HKG / ICN / NRT / SIN** — each has visa rules, immigration rules, markdown knowledge, and fixture data.
- `app/knowledge/airport_registry.json` also stores MCT skeletons for 14 other airports (DXB / FRA / LHR / CDG / AMS / JFK / ORD / LAX / SYD / BKK / IST / KUL / HND / TPE), but their visa / immigration / airport-guide markdown will be filled in Phase 2+ — queries against those airports currently return `verdict=unknown` and fall back to the rule tier.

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

## 接入方式 / Integrations

FlyAI Transit works in three tiers — pick what fits your workflow:

| Tier | Who it's for | How |
|---|---|---|
| **Tier 1 · MCP** | Claude Desktop, Cursor, Windsurf, Cline, Zed, Codex CLI, Gemini CLI, Aider, … | `flyai-transit-mcp` stdio server |
| **Tier 2 · OpenAPI** | ChatGPT Actions, LangChain, Dify, Coze, raw httpx | FastAPI `/openapi.json` |
| **Tier 3 · CLI** | Any terminal, scripts, CI | `flyai-transit plan …` |

**Quick MCP setup** (Claude Desktop example):
```json
// ~/Library/Application Support/Claude/claude_desktop_config.json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Or use the helper command:
```bash
flyai-transit integrations --target claude-desktop --write
flyai-transit integrations --target cursor --write
flyai-transit integrations --target all          # print all 12 snippets
```

Full integration guide: [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)

## Documentation

- [Integration Guide](docs/INTEGRATIONS.md) — MCP setup for 12 clients + OpenAPI fallback
- [API Contract](docs/API.md) — endpoint schemas and examples
- [CLI Reference](docs/CLI.md) — command signatures and output templates
- [Business Rules](docs/SPEC.md) — MCT / baggage / visa / delay / DOH mapping
