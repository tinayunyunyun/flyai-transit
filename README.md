# flyai-transit · v0.2.0 公开预览

> **中转，不踩坑。**  
> 给首次出境、即将转机的中国旅客，一个诚实 + 可视 + 可分享的中转行动方案。

```bash
pipx install git+https://github.com/tinayunyunyun/flyai-transit
flyai-transit plan --in QR871 --out QR015 --via DOH --final-dest LHR
```

> 零配置、零 key、30 秒出完整方案（fixture 演示模式）。  
> 有邀请码解锁实时数据 → 见 [邀请码申请](#邀请码申请)

---

## Quick Start

### 30 秒 · Demo 模式（fixture 数据，无需任何配置）

```bash
# 1. 安装（需要 pipx；没有的话先 pip install pipx）
pipx install git+https://github.com/tinayunyunyun/flyai-transit

# 2. 出方案
flyai-transit plan \
  --in QR871 --out QR015 \
  --via DOH --final-dest LHR
```

stderr 会显示 `[演示模式 · fixture]`，JSON 内包含完整的 TransitPlan（visa 判定 / 最低中转时间 / 行李说明 / 过安检建议）。

### 5 分钟 · 实时数据（邀请码解锁）

```bash
flyai-transit plan \
  --in QR871 --out QR015 \
  --via DOH --final-dest LHR \
  --unlock FLYAI1
```

`--unlock` 传入邀请码后，CLI 本地解密 API key，向 Aviationstack 查询真实航班状态（gate / 实际出发时间 / 延误信息）。每日硬上限 20 次，超限自动降级 fixture。

### 5 分钟 · MCP 接入（Claude Desktop / Cursor / Windsurf / …）

```bash
# 写入配置（自动备份已有配置）
flyai-transit integrations --target claude-desktop --write

# 支持 12 个客户端：
# claude-desktop / claude-code / cursor / windsurf / cline / continue /
# zed / codex / gemini / aider / roo-code / raycast
flyai-transit integrations --target all   # 打印全部 12 份配置片段
```

重启 MCP 客户端后，直接问：_"帮我规划 4 月 17 日上海飞伦敦在多哈转机"_  
→ AI 自动调用 `transit_plan` 工具，返回结构化方案。

完整 MCP 接入说明：[docs/INTEGRATIONS.md](docs/INTEGRATIONS.md)

---

## 邀请码申请

本项目使用邀请码限量发放实时数据访问权，控制在 Aviationstack 免费额度内（100 calls/月）。

**申请方式**：
- 小红书：搜"flyai-transit"私信博主，说明使用场景
- 朋友圈：联系作者要一条邀请码

无邀请码也能用 Demo 模式（fixture 数据），覆盖 QR / CA / MU / CX / BA 等主流航线的典型中转场景。

---

## 截图

> _（V4 电影感分享页，本地 `flyai-transit preview --plan-id sha-lhr-via-doh-demo` 启动）_

```
flyai-transit preview --plan-id sha-lhr-via-doh-demo
# → 启动 uvicorn:8000 + Next.js:3847，自动打开浏览器
```

---

## 功能覆盖

| 功能 | 状态 |
|---|---|
| 过境签判断（中国护照 × 5 个枢纽） | ✅ Phase 1 |
| 最低中转时间（MCT）计算 | ✅ |
| 行李直挂 / 中转行李再托运判断 | ✅ |
| 延误应急方案 | ✅ |
| 分享页（Next.js V4 电影感） | ✅ |
| 邀请码解锁 / AES-GCM 本地解密 | ✅ |
| MCP 接入（12 客户端） | ✅ Phase 2 |
| 14 个机场 MCT 骨架 | ✅（visa/markdown 待补，Phase 3+） |

**Phase 1 完整覆盖机场（5 个）**：DOH · HKG · ICN · NRT · SIN  
其他 14 个机场（DXB / FRA / LHR / CDG / AMS / JFK / ORD / LAX / SYD / BKK / IST / KUL / HND / TPE）仅有 MCT 骨架，visa 查询返 `verdict=unknown`。

---

## 安装说明

详见 [docs/INSTALL.md](docs/INSTALL.md)。

```bash
# 验证安装
flyai-transit --version
flyai-transit-mcp --version

# 确认 ~/.local/bin 在 PATH（pipx 装完后如果命令找不到请执行）
export PATH="$HOME/.local/bin:$PATH"
# 建议写进 ~/.zshrc 或 ~/.bashrc
```

---

## 文档索引

| 文档 | 内容 |
|---|---|
| [docs/INSTALL.md](docs/INSTALL.md) | 安装 / PATH / pipx 排查 |
| [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md) | 12 个 MCP 客户端完整配置 |
| [docs/CLI.md](docs/CLI.md) | CLI 命令签名与输出说明 |
| [docs/API.md](docs/API.md) | FastAPI 端点 schema |
| [SECURITY.md](SECURITY.md) | 威胁模型 / 邀请码风险 / key rotation |

---

## 架构

```
flyai-transit/
├── app/                    Python 后端（FastAPI + 业务逻辑）
│   ├── models.py           Pydantic v2 schema（唯一真理来源）
│   ├── api.py              FastAPI 端点
│   ├── core/               业务规则（MCT / 行李 / visa / 延误 / compose）
│   ├── fetchers/           数据源（Aviationstack / ifly / flightqueue / 磁盘缓存）
│   └── knowledge/          知识库（机场信息 / visa 白名单 / 旅客经验）
├── cli/                    CLI（pipx 可装）
│   └── flyai_transit/
│       ├── commands.py     plan / delay / baggage / preview / integrations
│       ├── mcp_server.py   MCP stdio server（4 tools）
│       └── secrets.py      AES-GCM 邀请码解密
├── web/share/              Next.js 14 分享页（7+1 卡片 + Framer Motion）
├── tests/                  pytest（390 个测试）
├── docs/                   API / CLI / SPEC / INSTALL / INTEGRATIONS 文档
└── evals/                  评测场景
```

---

## 数据来源

| 数据源 | 覆盖 |
|---|---|
| Aviationstack | 实时航班状态 / gate / 延误（免费版 100 calls/月） |
| ifly.com | 375+ 机场航站楼地图 |
| flightqueue.com | 8000+ 机场安检队列估算 |
| 手工知识库 | 机场规则 / visa 白名单 / 旅客经验 |

---

## Developer Guide

```bash
git clone https://github.com/tinayunyunyun/flyai-transit
cd flyai-transit
pip install -e ".[dev]"
pytest tests/ -q            # 390 passed
ruff check .

# 本地全栈（uvicorn:8000 + Next.js:3847）
flyai-transit preview --plan-id sha-lhr-via-doh-demo
```

---

## 脚注

> **MCP 面板版本号**：Claude Desktop 等 MCP 客户端面板显示的 `flyai-transit v1.27.0` 是 MCP SDK（FastMCP）版本，不是本项目版本。跑 `flyai-transit --version` 或 `flyai-transit-mcp --version` 查本项目真实版本。

> **PATH 问题**：`pipx install` 完成后请确认 `~/.local/bin` 在 PATH。若 MCP 客户端提示找不到 `flyai-transit-mcp`，在终端运行 `export PATH="$HOME/.local/bin:$PATH"` 并重启客户端。

> **Aviationstack 免费版 coverage**：某些航班 `total=0` 属正常，方案自动走 `route_lookup` + 规则兜底不中断，`source_type` 字段标识数据来源。
