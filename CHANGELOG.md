# Changelog

本文档遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范，
版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/spec/v2.0.0.html)。

## [Unreleased]

---

## [0.2.0] — 2026-04-22

首次对外可分享版本（公开预览）。重点是**零配置体验 + 邀请码解锁 + 12 家 MCP
客户端即插即用**；多轮 Review（自检 + 独立 agent 交叉 Review）后封版。

### Added

- **Phase 1 · 零配置 fixture-first demo** (commit `01912a6`)
  - `app/fetchers/aviationstack.py` 默认 `AVIATIONSTACK_USE_FIXTURE=1`；无 key 时
    自动进演示模式并打印一行友好提示
  - `cli/flyai_transit/secrets.py`：用 `cryptography` 库实现 AES-GCM
    encrypt/decrypt + 本地 key 派生；`cli/flyai_transit/secrets.enc` 随 wheel 发布
  - 所有 CLI 子命令新增 `--unlock <邀请码>`（等价 env `FLYAI_UNLOCK_CODE`）
  - `flyai-transit preview`：一条命令启 uvicorn + Next.js 分享页 + 自动开浏览器
  - `tests/fixtures/aviationstack/` 扩充到 QR871/QR015/CA931/MU587/CX251/BA12
  - `web/share/mocks/plan_qr871_qr015.json` 预生成真 plan 样例（PVG→DOH→LHR）

- **Phase 1.5 · UX 修复** (commit `8c26a99`)
  - `app/knowledge/route_lookup.json`：16 家航司 ~150 条常见航线的 flight_iata →
    origin/dest IATA 速查表，API 返空时兜底填 `arrival_iata` / `departure_iata`
  - `PlanRequest.final_destination_iata`（用户显式指定，优先级最高）
  - `PlanRequest.nationality` 默认值从 `None` 改成 `"CN"`
  - `TransitPlan.request_meta` 回显 nationality / same_pnr / has_checked_baggage /
    final_destination_iata 四字段供前端"判断依据"meta 条显示
  - `web/share/components/sections/InfoStripSection.tsx` 顶部加 meta 条
  - `web/share/lib/mapPlanToSections.ts` DOH 等单航站楼机场不渲染"换航站楼"Section
  - CLI plan 命令改用 Click `prompt_required=False`：参数给齐不问，缺哪个问哪个
  - `docs/MCP_TOOL_SCHEMA_DECISION.md` 锁定 Session 2 的 tool schema
    required/default 策略

- **Phase 2 · MCP Server + 12 IDE 集成** (commit `1b90299`)
  - `cli/flyai_transit/mcp_server.py`：官方 `mcp` Python SDK，四 tool
    （`transit_plan` / `delay_emergency` / `baggage_check` / `open_share_page`）
  - `pyproject.toml` 新增 console script `flyai-transit-mcp`
  - `cli/flyai_transit/integrations.py` + 子命令 `flyai-transit integrations
    --target <ide> [--write]`：12 个客户端一键配置（claude-desktop / claude-code /
    cursor / windsurf / cline / continue / zed / codex / gemini / aider /
    roo-code / raycast）
  - `docs/INTEGRATIONS.md` 按 Tier 1 (MCP) / Tier 2 (OpenAPI) / Tier 3 (CLI) 分层

- **Phase 3c-A · 必修修复**（本 v0.2.0 rc → release 的 8 条）
  - `92e1201` **F1**: hatchling 打包补 `only-include = ["app", "cli/flyai_transit"]`
    + regression guard `tests/test_packaging.py` — 修 `pipx install` 后所有业务命令
    `ModuleNotFoundError: No module named 'app'` 的致命 bug
  - `1c4beb2` **F2+S6**: `app/core/visa.py` 的 `_WHITELIST_PATH` 切到
    `app/knowledge/visa_whitelist.json`（含 airside + 2018 中卡双边互免 + QR96h
    三条目的精校版本）；`git rm app/core/visa_whitelist.json`
  - `85a3c44` **F4**: `_DEFAULT_DISCLAIMER` 去掉硬编码 "卡塔尔航空"，改 "实际承运
    航司"；新增 `tests/test_visa_disclaimer.py` 覆盖 DOH/FRA/CDG/JFK/unknown
    五路径
  - `8ba5842` **F5**: `share_url` 改走 `FLYAI_SHARE_BASE_URL` env（默认
    `http://127.0.0.1:3847`）；同步改 docs / tests / mocks / evals
  - `3ccea84` **F8**: `MAX_CALLS_PER_DAY` default 全项目对齐 20
    （code / docstring / .env.example / docs/CLI.md / docs/INSTALL.md /
    docs/DATA_SOURCES.md / docs/SPEC.md）
  - `48187c1` **F3**: README / CHANGELOG "14 个转机枢纽" 修正为"Phase 1 完整
    覆盖 5 个（DOH/HKG/ICN/NRT/SIN）+ 14 个 MCT 骨架待补"
  - `88426f6` **F7**: README Quick Start 重写为 pipx + 邀请码 + MCP 三段式，旧的
    `pip install -e ".[dev]"` 路径下沉到 Developer Guide
  - _（本段，F6）_: CHANGELOG 补全本次 `[0.2.0]` 完整历程

- **Phase 3c-B · 建议项修复**（会话 6 处理，S1-S5 + S7-S10）
  - `ae79b77` **S9**: `pyproject.toml` 版本 `0.2.0a0` → `0.2.0rc1`
  - `93502e0` **S5**: `docs/INTEGRATIONS.md` 的 `<you>` 占位 → `USER` + 说明
  - `ac61c4c` **S3**: `app/fetchers/aviationstack.py` 新增 `AVIATIONSTACK_HTTPS` 开关（免费版默认
    HTTP；付费版置 `1` 启用 HTTPS）；`.env.example` 补注释；`SECURITY.md` 引用
  - `0c5eab9` **S2**: 新建 `SECURITY.md` skeleton — 威胁模型（邀请码低熵非加密 vault）、
    数据边界（API key HTTP 明文、本地 stdio 不出机器）、配额限制、key rotation 流程
  - `58848a0` **S1**: `preview` / `open_share_page` web/share 路径发现改为三步降级
    （`FLYAI_TRANSIT_WEB_SHARE` env → `cwd/web/share` → 源码树相对路径）；找不到时
    输出清晰错误提示；新增 `tests/test_preview_path.py` 覆盖三分支
  - `350c5e4` **S7**: `flyai-transit preview` 子进程 stdout/stderr 落盘到
    `~/.cache/flyai-transit/preview-api-<ts>.log` / `preview-web-<ts>.log`；超时提示附日志路径
  - `1a39125` **S4**: 收紧热路径 `except Exception`：`mcp_server._server_up` →
    `(httpx.HTTPError, OSError)`；`_print_version` → `(ImportError, PackageNotFoundError)`；
    `_scan_fixtures_for_departures` `logger.debug` 升级为 `logger.warning`；
    `compose.py` 两处文件加载 narrow 到 `(OSError, json.JSONDecodeError)`；
    新增 `tests/test_exception_narrowness.py` grep 式断言
  - `765ad92` **S8**: MCP tool 参数统一命名 —— `inbound` → `inbound_flight`，
    `outbound` → `outbound_flight`，`via` → `transit_airport`（三个工具全改）；
    `docs/MCP_TOOL_SCHEMA_DECISION.md` 更新参数表；`tests/test_mcp_server.py` 同步
  - `98e4830` **S10**: `visa_whitelist.json` schema 加可选 `disclaimer` 字段；
    `app/core/visa.py` 命中条目后用 `entry.disclaimer`（若非空），否则回落全局默认；
    `tests/test_visa_disclaimer.py` 新增两条 S10 测试

### Changed

- `README.md` Quick Start 整段重写；旧的 dev workflow 下沉（见 F7）
- `CHANGELOG.md` / `README.md` 里 "14 transit hubs" 的宣传 → 明确 "5 covered + 14
  MCT skeleton"（见 F3）
- `app/core/visa.py` 的 visa 判定数据源：`app/core/visa_whitelist.json`（已删）→
  `app/knowledge/visa_whitelist.json`（三层验证过的多条目版本）
- `app/fetchers/aviationstack.py` `MAX_CALLS_PER_DAY` default `5 → 20`；配套 docs
  全量对齐（见 F8）
- `_DEFAULT_DISCLAIMER` 不再点名 "卡塔尔航空"，改 carrier-agnostic 的
  "请以实际承运航司值机柜台..."（见 F4）
- `share_url` 构造方式：hardcoded `https://transit.fly.ai/plan/...` →
  `{FLYAI_SHARE_BASE_URL}/plan/...`（见 F5）
- `PlanRequest.nationality` 默认值：`Optional[str] = None` → `str = "CN"`（Phase 1.5）
- Phase 3a 独立的 5 条 rc 修复（`43304ba` / `0a882ce` / `d0cb87e` / `98094c9` /
  `2b7f7e0`）在自检阶段 land：CLI 输出补 request_meta、Continue YAML 迁移说明、
  Cline/Roo Code 配置文件路径修正、Zed 配置 shape 对齐官方 schema、
  flyai-transit-mcp 加 --help / --version

### Fixed

- **F1**: hatchling 默认只打包与 project.name 同名的目录 → `pipx install` 后
  `app/` 和 `cli/flyai_transit/` 都不进 wheel → 任何业务命令
  `ModuleNotFoundError: No module named 'app'`（会话 4 交叉 Review 列为阻塞发布
  的头号问题；`tests/test_packaging.py` 作为回归 guard）
- **F2**: runtime 加载的 `app/core/visa_whitelist.json` 只有 1 条过时 96h TWOV
  规则；精校的 multi-entry 版本在 `app/knowledge/` 睡大觉 → CN+DOH 返
  `twov_eligible` 而非正确的 `not_required`
- **F4**: 默认 disclaimer 硬编码 "请以卡塔尔航空..." → FRA/CDG/JFK 等非 QR
  主场航线的用户看到会被误导
- **F5**: `share_url` 使用未注册域名 `transit.fly.ai` → 每条分享链接是死链 + 潜在
  被抢注钓鱼
- **F8**: `MAX_CALLS_PER_DAY` 代码默认 (5) 与文档 (20) 不一致 → 实际 pipx 用户
  无 `.env` 时只有 5/day，威胁模型写错

### Security

- 邀请码方案：`cli/flyai_transit/secrets.enc` 含 AES-GCM 加密的 API key；邀请码
  作为 key derivation 口令，客户端本地解密后才能调 Aviationstack 真 API。
  泄露一条邀请码不会直接泄露明文 key，但低熵的 `FLYAI{N}` 依赖每日 20 次硬上限
  作为二道防线
- Aviationstack 代理/防火墙阻断时走规则兜底，`source_url != aviationstack.com`
  可识别
- 完整威胁模型 + key rotation 流程由 `SECURITY.md` 覆盖（会话 6 留 skeleton、
  会话 7 Phase 4 定稿）

### Known Limitations

- MCP 客户端面板显示的 `flyai-transit v1.27.0` 是 MCP SDK（FastMCP）版本，
  非本项目版本；无公开 API 可覆盖
- Aviationstack 免费版 coverage 斑驳：某些航班 `total=0` 属正常，系统自动走
  `route_lookup` + 规则兜底不中断
- `web/visual-tuning/compare.py` 不存在：视觉回归目前是 V4 HTML 人工对比
- Phase 1 只完整覆盖 5 个枢纽机场的 visa / immigration / markdown；另外 14 个机场
  只有 `airport_registry.json` 里的 MCT 骨架，visa 查询返 `verdict=unknown`

---

## [0.1.1] — 2026-04-17

### Added
- `CHANGELOG.md`：从本版本起开始记录变更。
- `.gitignore`：补强忽略规则，排除 `视觉效果参考/`（176MB 视频素材）、`bp/*.pdf`（4MB PDF 构建产物）、`bp/demo.png`、`Figma make页面展示/`、以及 `.claude/settings.local.json` 与 `.claude/worktrees/` 等用户私有状态。

### Fixed
- `web/share/app/globals.css`：补回 `h1-h6 { font-weight: 700 }` 与 `.hero__title { font-weight: 700 }`，消除 Tailwind preflight 把标题字重重置为 400 的副作用。确保分享页与 `web/visual-tuning/transit-demoV4.html` 参考稿在 5 个 scroll 点字重完全一致。

### Security
- 验证 `.env`（含 `AVIATIONSTACK_API_KEY`）未被 git 追踪，自 v0.1.0 起就在 `.gitignore` 内。

---

## [0.1.0] — 2026-04-17

### Added
- 初始化 flyai-transit 独立 git 仓库。在此之前项目以散文件形式寄存在父仓库 `flyai bb/` 内、未入 git。
- **FastAPI 后端** (`app/`)：转机计划生成 / 延误应急 / 行李判断三条 API。Phase 1 完整覆盖 5 个枢纽（DOH / HKG / ICN / NRT / SIN —— 含 visa 白名单、immigration 规则、airport markdown、fixture 样本）；`app/knowledge/airport_registry.json` 另存 14 个机场（DXB / FRA / LHR / CDG / AMS / JFK / ORD / LAX / SYD / BKK / IST / KUL / HND / TPE）的 MCT 骨架，visa / immigration / markdown 将在后续版本补齐，当前会返 `verdict=unknown`。
- **Aviationstack 集成** (`app/fetchers/aviationstack.py`)：三层降级保护——fixture → 磁盘缓存（10 分钟 TTL）→ 真 API；每日调用硬上限 `AVIATIONSTACK_MAX_CALLS_PER_DAY`。
- **Next.js 分享页** (`web/share/`)：V4 电影感设计，与 `web/visual-tuning/transit-demoV4.html` 像素级对齐。
- **CLI 四技能** (`cli/flyai_transit/`)：`flyai-transit plan / delay / baggage` 三条命令。
- **测试** (`tests/`)：16 个测试模块覆盖 API、CLI、核心业务逻辑（MCT / queues / visa / baggage）与 Aviationstack fetcher。

---

[Unreleased]: https://github.com/tinayunyunyun/flyai-transit/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/tinayunyunyun/flyai-transit/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/tinayunyunyun/flyai-transit/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/tinayunyunyun/flyai-transit/releases/tag/v0.1.0
