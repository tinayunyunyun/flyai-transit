# flyai-transit · v0.2.0 Public Preview

> **Layover, without the landmines.**  
> An honest, visual, shareable transit guide for Chinese travelers connecting through international hubs.

```bash
pipx install git+https://github.com/tinayunyunyun/flyai-transit
flyai-transit plan --in QR871 --out QR015 --via DOH --final-dest LHR
```

> Zero-config, zero API key, full plan in 30 seconds (fixture demo mode).  
> Unlock live data with an invite code → see [Invite Codes](#invite-codes)

---

## Quick Start

### 30 seconds · Demo mode (no API key required)

```bash
# Install (requires pipx)
pipx install git+https://github.com/tinayunyunyun/flyai-transit

# Generate a transit plan
flyai-transit plan \
  --in QR871 --out QR015 \
  --via DOH --final-dest LHR
```

Outputs a full `TransitPlan` JSON with visa verdict, minimum connection time, baggage handling, and security queue advice. `stderr` shows `[demo mode · fixture]`.

### 5 minutes · Live data (invite code)

```bash
flyai-transit plan \
  --in QR871 --out QR015 \
  --via DOH --final-dest LHR \
  --unlock FLYAI1
```

The invite code locally decrypts the Aviationstack API key (AES-GCM). Live gate/delay data is fetched directly from your machine. Hard cap: 20 API calls/day; auto-falls back to fixture on exhaustion.

### 5 minutes · MCP integration (Claude Desktop / Cursor / Windsurf / …)

```bash
# Write config (auto-backs up existing)
flyai-transit integrations --target claude-desktop --write

# Supports 12 clients:
# claude-desktop / claude-code / cursor / windsurf / cline / continue /
# zed / codex / gemini / aider / roo-code / raycast
flyai-transit integrations --target all   # print all 12 config snippets
```

After restarting your MCP client, ask: _"Plan my April 17 Shanghai→London layover in Doha"_  
→ The AI calls `transit_plan` and returns a structured plan.

Full MCP guide: [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)

---

## Invite Codes

Invite codes rate-limit access to keep usage within the Aviationstack free tier (100 calls/month).

**How to get one**: DM the author on Xiaohongshu (search "flyai-transit") with your use case.

Demo mode works without any code — fixture data covers typical layover scenarios for QR / CA / MU / CX / BA routes.

---

## Coverage

| Feature | Status |
|---|---|
| Transit visa check (CN passport × 5 hubs) | ✅ Phase 1 |
| Minimum connection time (MCT) | ✅ |
| Baggage through-check / re-check decision | ✅ |
| Delay contingency plan | ✅ |
| Shareable visual plan page (Next.js V4) | ✅ |
| Invite code unlock / AES-GCM local decrypt | ✅ |
| MCP server (12 clients) | ✅ Phase 2 |
| 14 airport MCT skeletons | ✅ (visa/markdown pending Phase 3+) |

**Phase 1 fully covered airports (5)**: DOH · HKG · ICN · NRT · SIN  
Fourteen additional airports (DXB / FRA / LHR / CDG / AMS / JFK / ORD / LAX / SYD / BKK / IST / KUL / HND / TPE) have MCT skeletons only; visa queries return `verdict=unknown`.

---

## Documentation

| Doc | Content |
|---|---|
| [docs/INSTALL.md](docs/INSTALL.md) | Installation, PATH setup, pipx troubleshooting |
| [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) | Full config for 12 MCP clients |
| [docs/CLI.md](docs/CLI.md) | CLI command signatures and output reference |
| [docs/API.md](docs/API.md) | FastAPI endpoint schemas |
| [SECURITY.md](SECURITY.md) | Threat model, invite code risk, key rotation |

---

## Footnotes

> **MCP panel version**: The `flyai-transit v1.27.0` shown in MCP client panels is the FastMCP SDK version, not this project's version. Run `flyai-transit --version` or `flyai-transit-mcp --version` for the real version.

> **PATH after pipx**: If your MCP client can't find `flyai-transit-mcp`, ensure `~/.local/bin` is in your PATH: `export PATH="$HOME/.local/bin:$PATH"` and restart the client.

> **Aviationstack free-tier gaps**: Some flights return `total=0` — this is normal for certain routes/dates. The system automatically falls back to `route_lookup` + rule-based inference without interrupting plan generation. The `source_type` field in each plan section identifies the data provenance.
