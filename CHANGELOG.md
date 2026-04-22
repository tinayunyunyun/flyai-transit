# Changelog

本文档遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 规范，
版本号遵循 [Semantic Versioning](https://semver.org/lang/zh-CN/spec/v2.0.0.html)。

## [Unreleased]

待发布的改动。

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

[Unreleased]: https://github.com/yunzhi/flyai-transit/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/yunzhi/flyai-transit/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/yunzhi/flyai-transit/releases/tag/v0.1.0
