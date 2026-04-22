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

零配置、三条命令。

### 30 秒 · Demo mode（fixture 数据，无需任何 key / env）

```bash
# 1. 安装
pipx install git+https://github.com/USER/flyai-transit
#   （Phase 4 之前请用 pipx install "/path/to/flyai-transit" 安装本地 clone）

# 2. 出方案 — 零配置，自动走 fixture 样例
flyai-transit plan --in QR871 --out QR015 --via DOH --final-dest LHR
#   → 完整 TransitPlan JSON；stderr 会提示"演示模式（fixture）"
```

`FLYAI_SHARE_BASE_URL`（默认 `http://127.0.0.1:3847`）决定 `share_url`
用什么域名；本地预览留默认就好，部署到公网时再覆盖。

### 5 分钟 · 真实数据（邀请码解锁）

```bash
flyai-transit plan --in QR871 --out QR015 --via DOH --final-dest LHR --unlock FLYAI1
#   → 命中 Aviationstack 真 API；gate / actual_departure 等字段填入
#   → 每日硬上限 AVIATIONSTACK_MAX_CALLS_PER_DAY=20，超限自动降级到 fixture / rule
```

邀请码怎么拿：小红书私信作者 / 朋友圈要。一码对应一次性解密密钥，泄露也会被
每日 20 次的硬上限拦住；完整威胁模型见 `SECURITY.md`（v0.2.0 发布定稿）。

### 5 分钟 · MCP 接入（Claude Desktop / Cursor / Windsurf / …）

一条命令写配置：

```bash
flyai-transit integrations --target claude-desktop --write
# 支持 claude-desktop / claude-code / cursor / windsurf / cline / continue /
# zed / codex / gemini / aider / roo-code / raycast 共 12 个客户端
```

详见 [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)。

### 环境变量（可选）

| 变量 | 默认 | 说明 |
|---|---|---|
| `FLYAI_UNLOCK_CODE` | — | 邀请码（等价 `--unlock`） |
| `FLYAI_SHARE_BASE_URL` | `http://127.0.0.1:3847` | `share_url` 的 base；部署到公网时改这里 |
| `AVIATIONSTACK_USE_FIXTURE` | `1` | 无 key 默认走 fixture；`--unlock` 解锁时自动切 `0` |
| `AVIATIONSTACK_MAX_CALLS_PER_DAY` | `20` | 每日真 API 调用硬上限 |

> 脚注 · MCP 客户端面板显示的 "flyai-transit v1.27.0" 是 MCP SDK 版本，不是本
> 项目版本号（FastMCP 自动注入，无公开 API 覆盖）。跑 `flyai-transit --version`
> 或 `flyai-transit-mcp --version` 看真版本。
>
> 脚注 · `pipx install` 完成后请确认 `~/.local/bin` 在 PATH，否则所有 MCP
> 客户端都找不到 `flyai-transit-mcp` 命令。
>
> 脚注 · Aviationstack 免费版 coverage 斑驳，某些航班 `total=0` 属正常；
> 方案自动走 `route_lookup` + 规则兜底不中断。

---

## Developer Guide

```bash
# 从源码开发（editable install + 跑测试）
git clone https://github.com/USER/flyai-transit
cd flyai-transit
pip install -e ".[dev]"
pytest tests/ -q            # 383 passed
ruff check .

# 启动完整本地栈（FastAPI + Next.js 分享页）
flyai-transit preview --plan-id sha-lhr-via-doh-demo
#   一条命令拉起 uvicorn:8000 + next:3847，Ctrl+C 同时关

# 单独跑 FastAPI
uvicorn app.api:app --reload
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
