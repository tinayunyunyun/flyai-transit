# Release Notes — v0.2.0 Public Preview

**发布日期**: 2026-04-22  
**GitHub**: https://github.com/tinayunyunyun/flyai-transit  
**安装**: `pipx install git+https://github.com/tinayunyunyun/flyai-transit`

---

## 版本亮点

### 零配置 Demo 模式
无需任何 API key 或 env 配置，`pipx install` 后一条命令即可获得完整 TransitPlan JSON。
内置 fixture 覆盖 QR / CA / MU / CX / BA 等主流航司的典型中转场景（DOH / HKG / ICN / NRT / SIN）。

### 邀请码解锁实时数据
Aviationstack API key 以 AES-GCM 加密后存入仓库（`cli/flyai_transit/secrets.enc`）。  
用户传入邀请码 `--unlock FLYAI1`，CLI 本地派生密钥、解密、向 Aviationstack 查询实时数据。  
无邀请码自动走 fixture 兜底，方案不中断。每日硬上限 20 次 API 调用。

### 11 IDE / AI 客户端即插即用
一条命令 `flyai-transit integrations --target <client> --write` 写入配置，支持：
claude-desktop · claude-code · cursor · windsurf · cline · continue ·
zed · codex · gemini · aider · roo-code · raycast  
MCP stdio 传输，无需开任何本地服务。

### 中文优先，诚实为本
- 签证判断输出中文结论（无需大使馆措辞猜谜）
- Phase 1 完整覆盖 5 个枢纽，未覆盖机场明确返 `verdict=unknown`，不胡说
- 方案回显请求假设（国籍 / 同票 / 行李 / 终点），用户看得出来哪里不对

### Fixture-first 架构
三层降级保护：fixture → 磁盘缓存（10 min TTL）→ 真 API。  
Aviationstack 挂了、额度用完、没 key，都能出方案，`source_type` 标明数据来源。

---

## 已修复的 Review 发现（22 项）

本版本经过两轮 Review（自检 Phase 3a + 交叉 Review Phase 3b）后进行了系统性修复。

### Phase 3a 自检修复（5 项）

| 编号 | 文件 / 功能 | 问题 | 修复 |
|---|---|---|---|
| –  | `cli/__main__.py` | CLI plan 输出缺 `request_meta` 字段 | 补全 request_meta 回显 |
| –  | `docs/INTEGRATIONS.md` | Continue 集成文档标注 YAML 迁移注意事项 + Aider 上游 caveat | 补注释 |
| –  | Cline / Roo Code | 配置文件路径指向错误的 MCP settings 文件 | 修正为专用 MCP settings 路径 |
| –  | Zed | 配置 JSON shape 与官方 schema 不符 | 对齐官方 schema |
| –  | `flyai-transit-mcp` | 缺少 `--help` 和 `--version` | 补全 |

### Phase 3c-A 必修修复（8 项）

| 编号 | 文件 / 功能 | 问题 | 修复 |
|---|---|---|---|
| **F1** | `pyproject.toml` hatchling 打包 | `pipx install` 后所有命令 `ModuleNotFoundError: No module named 'app'` | `only-include = ["app", "cli/flyai_transit"]`；新增 packaging regression guard |
| **F2+S6** | `app/core/visa.py` + `visa_whitelist.json` | 运行时加载的白名单只有 1 条过时规则，正确版本在 `app/knowledge/` 无人使用 | 切换数据源为 `app/knowledge/visa_whitelist.json`，旧文件删除 |
| **F3** | README / CHANGELOG | "支持 14 个转机枢纽"夸大；实际仅 5 个完整覆盖 | 修正为"5 covered + 14 MCT skeleton"，全文对齐 |
| **F4** | `app/core/visa.py` `_DEFAULT_DISCLAIMER` | 硬编码"卡塔尔航空"，非 QR 航线用户看到会被误导 | 改为 carrier-agnostic"请以实际承运航司..."；测试覆盖 5 路径 |
| **F5** | `share_url` 构造 | 使用未注册域名 `transit.fly.ai`，所有分享链接是死链 | 改走 `FLYAI_SHARE_BASE_URL` env（默认 `http://127.0.0.1:3847`） |
| **F7** | README Quick Start | 仍以 `pip install -e ".[dev]"` 为主路径，与 pipx 目标不符 | 重写为 pipx + 邀请码 + MCP 三段式 |
| **F8** | `MAX_CALLS_PER_DAY` | 代码默认 5，文档写 20，不一致 | 全项目对齐 20（code / docstring / .env.example / 4 个 doc 文件） |
| **F6** | CHANGELOG | `[0.2.0]` 段落不完整 | 回填完整历程 + commit SHA |

### Phase 3c-B 建议项修复（9 项）

| 编号 | 文件 / 功能 | 问题 | 修复 |
|---|---|---|---|
| **S1** | `preview` / `open_share_page` | `web/share` 路径解析失败时无可操作报错 | 三步降级（env → cwd → 源码树），失败时输出清晰路径提示；测试三分支 |
| **S2** | `SECURITY.md` | 无安全文档 | 新建，覆盖威胁模型 / 数据边界 / 配额 / key rotation |
| **S3** | Aviationstack fetcher | HTTPS 开关缺失，所有用户走 HTTP | 新增 `AVIATIONSTACK_HTTPS` env（默认 0，付费版置 1）；`.env.example` 补注释 |
| **S4** | 热路径 `except Exception` | 过宽异常捕获掩盖真实错误 | 收紧到 `(httpx.HTTPError, OSError)` / `(ImportError, PackageNotFoundError)` 等；测试 grep 断言 |
| **S5** | `INTEGRATIONS.md` | `<you>` 占位符未替换 | 改为 `USER` + 说明"Phase 4 替换为真实 slug" |
| **S7** | `preview` 子进程 | stdout/stderr 丢失，调试无从下手 | 落盘到 `~/.cache/flyai-transit/preview-*.log`；超时提示附日志路径 |
| **S8** | MCP tool 参数名 | `inbound` / `outbound` / `via` 与 CLI / Pydantic 字段名不一致 | 统一为 `inbound_flight` / `outbound_flight` / `transit_airport`；3 工具全改；文档 + 测试同步 |
| **S9** | `pyproject.toml` version | `0.2.0a0` 表义不清 | 升为 `0.2.0rc1`（Phase 3c-B）→ `0.2.0`（本次发布） |
| **S10** | `visa_whitelist.json` schema | 不支持条目级别的自定义 disclaimer | 新增可选 `disclaimer` 字段；命中条目时优先用条目 disclaimer，否则回落全局默认；测试覆盖 |

---

## Known Limitations (I1–I6)

以下限制在 v0.2.0 已知、已评估、有意接受或列入后续路线图。

| ID | 限制 | 说明 |
|---|---|---|
| **I1** | MCP 面板显示 SDK 版本 | MCP 客户端面板显示的 `flyai-transit v1.27.0` 是 FastMCP SDK 版本，无公开 API 覆盖；跑 `flyai-transit --version` 查真实版本 |
| **I2** | Aviationstack 免费版斑驳 coverage | 某些航班 `total=0`，系统自动走 route_lookup + 规则兜底；`source_type` 标明来源 |
| **I3** | 视觉回归无自动化 | `web/visual-tuning/compare.py` 不存在，目前靠 V4 HTML 人工对比 |
| **I4** | 仅 5 个机场完整覆盖 | DOH / HKG / ICN / NRT / SIN；另外 14 个机场仅 MCT 骨架，visa 返 `verdict=unknown` |
| **I5** | 邀请码低熵 | `FLYAI{N}` 离线可暴力破解，安全性依赖每日 20 次硬上限（见 SECURITY.md §6 Gap 1） |
| **I6** | HTTP 传输 API key | 免费版 Aviationstack 强制 HTTP；API key 在路径上明文（见 SECURITY.md §6 Gap 2） |

---

## 后续路线图

### Phase 5A · 云端部署（可选，最快 1 天）

将当前本地分享页（Next.js）部署到 Vercel / Railway，同时迁移到 Scheme C（Cloudflare Worker 代理 Aviationstack），彻底解决 HTTP 传输和低熵邀请码问题。

- 完整步骤已文档化在 `plans/flyai-transit-v0.2.0-public-preview.md` Phase 5 附录
- 适合时机：有稳定用户群、需要长期运维时

### Phase 5B · 扩展机场覆盖（5 → 14）

补全 DXB / FRA / LHR / CDG / AMS / JFK / ORD / LAX / SYD / BKK / IST / KUL / HND / TPE 的 visa 白名单、immigration 规则和机场 markdown。

- 每个机场约 2-4 小时人工知识整理
- 无技术依赖，随时可拆分成小任务并行

### Phase 5C · 分享页截图 + 社交分发

- CLI 新增 `flyai-transit screenshot` 命令，调 Playwright 截 Next.js 分享页
- 输出一张适合小红书 / 微信的 1080×1920 长图
- 无需用户懂任何技术，一条命令搞定
