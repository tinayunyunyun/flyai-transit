# FlyAI Transit — Integration Guide

Connect FlyAI Transit to your AI assistant or coding environment in under 2 minutes.

## Prerequisites

```bash
pipx install git+https://github.com/USER/flyai-transit
# USER 为作者的 GitHub 账号，Phase 4 发布后替换为真实 slug。
# Verify:
flyai-transit-mcp --help   # should print usage
```

> **Invite code** (`FLYAI_UNLOCK_CODE`): leave blank for fixture/demo mode.  
> Contact the author for a code that unlocks live Aviationstack data.

---

## Tier 1 · MCP Native Clients (paste and go)

All clients below use the same MCP stdio transport via `flyai-transit-mcp`.  
Use `flyai-transit integrations --target <name>` to print the exact snippet,  
or `--write` to auto-merge it into the config file (backs up first).

---

### Claude Desktop (macOS)

**Config file**: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write:
```bash
flyai-transit integrations --target claude-desktop --write
```

After restarting Claude Desktop, ask: *"帮我规划 4 月 17 日上海飞伦敦在多哈转机"* — Claude will automatically call `transit_plan`.

---

### Claude Code (CLI / IDE extension)

```bash
# Fastest: one-line registration
claude mcp add flyai-transit flyai-transit-mcp

# Or add to .claude/settings.json:
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Verify: `claude mcp list` should show `flyai-transit`.

---

### Cursor

**Global config**: `~/.cursor/mcp.json`  
**Workspace config**: `.cursor/mcp.json` (project root)

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write (global):
```bash
flyai-transit integrations --target cursor --write
```

---

### Windsurf

**Config file**: `~/.codeium/windsurf/mcp_config.json`

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write:
```bash
flyai-transit integrations --target windsurf --write
```

---

### Cline (VSCode extension)

Easiest: in VSCode, click the **MCP Servers** icon in the Cline sidebar →
*Configure* → *Edit MCP Servers*. Cline opens its dedicated settings file
(it is **not** your VSCode `settings.json`):

```
~/Library/Application Support/Code/User/globalStorage/saoudrizwan.claude-dev/settings/cline_mcp_settings.json
```

Paste:

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write (writes directly to the file above):
```bash
flyai-transit integrations --target cline --write
```

---

### Roo Code (VSCode extension, Cline fork)

Roo Code uses two MCP files: global `mcp_settings.json` (in its extension
globalStorage) or per-project `.roo/mcp.json`. Open via **MCP Servers icon →
Edit Global MCP** (or Edit Project MCP). Same structure as Cline:

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write (targets the global file):
```bash
flyai-transit integrations --target roo-code --write
```

---

### Continue.dev

Continue is transitioning from JSON (`~/.continue/config.json`) to YAML
(`.continue/config.yaml` or `.continue/mcpServers/<name>.yaml`). Both
still work; pick whichever matches your installed version.

**JSON (`~/.continue/config.json`, legacy)**:
```json
{
  "mcpServers": [
    {
      "name": "flyai-transit",
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  ]
}
```

**YAML (`~/.continue/mcpServers/flyai-transit.yaml`, recommended on recent builds)**:
```yaml
name: flyai-transit
command: flyai-transit-mcp
env:
  FLYAI_UNLOCK_CODE: ""
```

Auto-write (generates the JSON form):
```bash
flyai-transit integrations --target continue --write
```

> MCP tools in Continue are only available in **Agent** mode.

---

### Zed Editor

**Config file**: `~/.config/zed/settings.json`

```json
{
  "context_servers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "args": [],
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write:
```bash
flyai-transit integrations --target zed --write
```

---

### Codex CLI (OpenAI)

**Config file**: `~/.codex/config.toml`

```toml
[mcp_servers.flyai-transit]
command = "flyai-transit-mcp"

[mcp_servers.flyai-transit.env]
FLYAI_UNLOCK_CODE = ""  # your invite code, or leave blank for demo mode
```

Auto-write:
```bash
flyai-transit integrations --target codex --write
```

---

### Gemini CLI (Google)

**Config file**: `~/.gemini/settings.json`

```json
{
  "mcpServers": {
    "flyai-transit": {
      "command": "flyai-transit-mcp",
      "env": { "FLYAI_UNLOCK_CODE": "" }
    }
  }
}
```

Auto-write:
```bash
flyai-transit integrations --target gemini --write
```

---

### Aider

> **Heads-up**: Aider's upstream CLI does not (yet) ship native MCP support.
> The snippet below targets community MCP plugins/forks (e.g. `aider-mcp`).
> If you are on upstream Aider, prefer Tier 3 (CLI) for now.

Add to `.aider.conf.yml` in your project root:

```yaml
mcp-servers:
  flyai-transit:
    command: flyai-transit-mcp
    env:
      FLYAI_UNLOCK_CODE: ""  # your invite code
```

Auto-write (current directory):
```bash
flyai-transit integrations --target aider --write
```

---

### Raycast AI (macOS)

Manual setup (no auto-write):

1. Install **MCP Bridge** from Raycast Store.
2. In Raycast Preferences → Extensions → MCP Bridge, add:
   - **Name**: `flyai-transit`
   - **Command**: `flyai-transit-mcp`
   - **Env**: `FLYAI_UNLOCK_CODE=<your invite code>`

---

## Tier 2 · OpenAPI / Function-calling Clients

FlyAI Transit's FastAPI backend automatically exposes an OpenAPI 3.1 schema.  
Start it once, then point any OpenAPI-compatible client at it.

### Start the backend

```bash
# In your terminal (keep it running):
uvicorn app.api:app --host 127.0.0.1 --port 8000
# Schema available at: http://localhost:8000/openapi.json
```

---

### ChatGPT Custom GPT / Actions

1. In the Custom GPT builder → **Configure** → **Add action**.
2. Import schema URL: `http://localhost:8000/openapi.json`  
   (requires a public URL for production; use ngrok for quick testing).
3. Set Authentication to **None** (local) or API key (if you add middleware).

---

### LangChain / LlamaIndex

```python
from langchain.agents import load_tools
from langchain_community.agent_toolkits.openapi import planner
from langchain_community.utilities import RequestsWrapper
import yaml, httpx

spec = httpx.get("http://localhost:8000/openapi.json").json()
tools = planner.create_openapi_agent(spec, RequestsWrapper(), llm)
```

---

### Dify / Coze / FastGPT

1. Add a **Custom Tool** or **HTTP Request** node.
2. Point the endpoint at `http://localhost:8000/v1/plan` (POST).
3. Paste the request schema from `GET /openapi.json`.

---

### Direct Python / httpx

```python
import httpx, json

resp = httpx.post(
    "http://localhost:8000/v1/plan",
    json={
        "inbound_flight": "QR871",
        "outbound_flight": "QR015",
        "transit_airport": "DOH",
        "final_destination_iata": "LHR",
        "nationality": "CN",
    },
    timeout=30,
)
plan = resp.json()
print(plan["time_pressure"], plan["share_url"])
```

Full API reference: [`docs/API.md`](./API.md)

---

## Tier 3 · Pure CLI (always works)

The CLI is the guaranteed fallback — no IDE, no backend, no network required  
(fixture/demo mode works offline).

```bash
# Basic transit plan (demo mode)
flyai-transit plan --in QR871 --out QR015 --via DOH

# Full plan with live data
flyai-transit plan \
  --in QR871 --out QR015 --via DOH \
  --final-dest LHR --date 2026-04-17 \
  --unlock <invite-code>

# Delay emergency
flyai-transit delay --in QR871 --out QR015 --via DOH --delay 45

# Baggage check only
flyai-transit baggage --in QR871 --out QR015 --via DOH --tag-dest LHR

# Open visual share page
flyai-transit preview --plan-id sha-lhr-via-doh-demo
```

MCP is optional — the CLI always works first.  
Full CLI reference: [`docs/CLI.md`](./CLI.md)

---

## Available MCP Tools

| Tool | Purpose | Required params |
|---|---|---|
| `transit_plan` | Full transit plan (MCT / immigration / baggage / visa) | `inbound`, `outbound`, `via`, `final_destination` |
| `delay_emergency` | Delay recovery: can we catch the flight? | `inbound`, `outbound`, `via`, `delay_minutes` |
| `baggage_check` | Quick re-check judgment | `inbound`, `outbound`, `via` |
| `open_share_page` | Launch local preview + return URL | `plan_id` |

### Schema defaults (per `MCP_TOOL_SCHEMA_DECISION.md`)

| Field | Default | Note |
|---|---|---|
| `final_destination` | **required** | Free API can't infer this — AI will ask |
| `nationality` | `"CN"` | Chinese passport; AI confirms before calling |
| `same_pnr` | `true` | Same booking assumed |
| `has_checked_baggage` | `true` | Long-haul default |

---

## Troubleshooting

**`flyai-transit-mcp: command not found`**  
→ Make sure you installed with `pipx install flyai-transit` (not `pip install -e .`).  
  After pipx install, `~/.local/bin` should be in your `PATH`.

**Tool called but returns fixture data**  
→ `FLYAI_UNLOCK_CODE` is empty or incorrect. Set it in the client's `env` block.

**Claude Desktop doesn't show the tools**  
→ Restart Claude Desktop fully after editing `claude_desktop_config.json`.

**Cursor / Windsurf path issues**  
→ All configs use the bare command `flyai-transit-mcp` (not an absolute path),  
  which works after `pipx install`. If pipx bin dir isn't in PATH, add it:  
  ```bash
  export PATH="$HOME/.local/bin:$PATH"   # add to ~/.zshrc or ~/.bashrc
  ```
