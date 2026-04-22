# flyai-transit 安装与使用指南

## 一、环境要求

- Python 3.11+
- pip / pipx
- Node.js 18+ + pnpm（仅前端分享页需要）

---

## 二、安装方式

### 方式 A：pipx 安装（推荐，命令全局可用）

```bash
# 安装 pipx（如尚未安装）
brew install pipx   # macOS
# or: pip install pipx

# 从本地目录安装
pipx install /path/to/flyai-transit

# 验证安装
flyai-transit --version
flyai-transit --help
```

### 方式 B：pip editable 安装（开发模式）

```bash
cd /path/to/flyai-transit

# 创建虚拟环境
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
# .venv\Scripts\activate    # Windows

# 安装依赖（含 dev extras）
pip install -e ".[dev]"

# 验证
flyai-transit --version
```

### 方式 C：直接运行（无需安装）

```bash
cd /path/to/flyai-transit
source .venv/bin/activate

# 以模块方式运行
AVIATIONSTACK_USE_FIXTURE=1 python -m cli.flyai_transit plan --in QR123 --out QR570 --via DOH
```

---

## 三、环境变量配置

```bash
# 复制示例配置
cp .env.example .env
# 编辑 .env 填入真实 API key（开发期不需要）
```

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `AVIATIONSTACK_USE_FIXTURE` | `1` | **开发期必须设为 1**，避免消耗真实 API 配额 |
| `AVIATIONSTACK_API_KEY` | — | 真实调用时填入 Aviationstack API key |
| `AVIATIONSTACK_MAX_CALLS_PER_DAY` | `20` | Aviationstack 每日调用上限（硬保护） |
| `FLYAI_SHARE_BASE_URL` | `http://127.0.0.1:3847` | share_url 使用的 base URL（部署到公网时覆盖） |
| `FLYAI_UNLOCK_CODE` | — | 邀请码（等价于 `--unlock <code>` 参数） |

---

## 四、启动后端 API 服务

```bash
cd /path/to/flyai-transit
source .venv/bin/activate

# 开发模式（fixture，不消耗配额）
AVIATIONSTACK_USE_FIXTURE=1 uvicorn app.api:app --reload --port 8000

# 健康检查
curl http://localhost:8000/health
# → {"status":"ok","version":"0.1.0"}
```

---

## 五、CLI 快速上手

### 生成转机方案（Mode A）

```bash
# 基础用法（自动使用 fixture，不消耗 API）
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit plan \
  --in QR123 \
  --out QR570 \
  --via DOH

# 带国籍（签证检查）
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit plan \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --date 2026-04-15 \
  --nationality CN

# 带行李信息
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit plan \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --baggage-tag-dest LHR \
  --no-separate-ticket

# 美化输出
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit plan \
  --in QR123 --out QR570 --via DOH | python3 -m json.tool
```

### 延误应急方案（Mode B）

```bash
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit delay \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --delay 45
```

### 行李直挂判断

```bash
# 分开购票，不同航司（应输出 recheck_required）
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit baggage \
  --in QR123 \
  --out LH456 \
  --via DOH \
  --separate-ticket

# 同航司，行李小票终点 LHR（应输出 likely_through）
AVIATIONSTACK_USE_FIXTURE=1 flyai-transit baggage \
  --in QR123 \
  --out QR570 \
  --via DOH \
  --tag-dest LHR
```

---

## 六、测试 API 端点

```bash
# 启动服务（另一终端）
AVIATIONSTACK_USE_FIXTURE=1 uvicorn app.api:app --reload --port 8000

# POST /v1/plan
curl -s -X POST http://localhost:8000/v1/plan \
  -H "Content-Type: application/json" \
  -d '{"inbound_flight":"QR123","outbound_flight":"QR570","transit_airport":"DOH","nationality":"CN"}' \
  | python3 -m json.tool

# POST /v1/delay
curl -s -X POST http://localhost:8000/v1/delay \
  -H "Content-Type: application/json" \
  -d '{"inbound_flight":"QR123","outbound_flight":"QR570","transit_airport":"DOH","delay_minutes":40}' \
  | python3 -m json.tool

# GET /plan/{id}  （用上面返回的 plan_id）
curl -s http://localhost:8000/plan/doh-20260411-qr123-qr570 | python3 -m json.tool

# POST /v1/baggage
curl -s -X POST http://localhost:8000/v1/baggage \
  -H "Content-Type: application/json" \
  -d '{"inbound_flight":"QR123","outbound_flight":"LH456","transit_airport":"DOH","separate_ticket":true}' \
  | python3 -m json.tool
```

---

## 七、Skill 安装（用于 Claude Code Agent）

```bash
# 手动拷贝 skill 文件到 Claude skills 目录
cp -r /path/to/flyai-transit/skills/transit-navigator \
      ~/.claude/skills/transit-navigator

# 验证
ls ~/.claude/skills/transit-navigator/
# SKILL.md  references/
```

安装后，在 Claude Code 中直接描述转机需求即可触发此 Skill：
- 中文：「我从上海飞伦敦经多哈转机，有 3 小时中转够吗？」
- 英文：「I have a 3-hour layover at DOH, is it enough?」

---

## 八、运行测试

```bash
cd /path/to/flyai-transit
source .venv/bin/activate

# 全部测试（应 ≥ 305 passed）
AVIATIONSTACK_USE_FIXTURE=1 pytest tests/ -q

# 仅 API 测试
AVIATIONSTACK_USE_FIXTURE=1 pytest tests/test_api.py -v

# 仅 CLI 测试
AVIATIONSTACK_USE_FIXTURE=1 pytest tests/test_cli.py -v

# 评测场景（4 个场景全部 PASS）
AVIATIONSTACK_USE_FIXTURE=1 python3 evals/run.py
```

---

## 九、前端分享页

```bash
cd /path/to/flyai-transit/web/share

# 安装依赖
pnpm install

# 开发服务器
pnpm dev
# → http://localhost:3000/plan/doh-demo

# 生产构建
pnpm build

# 预览生产构建
pnpm start
```

前端会优先从后端 API 获取真实数据，API 不可达时自动降级到 mock 数据（`doh-demo`、`doh-delay-demo`）。

---

## 十、已知限制

- Aviationstack 免费版：100 次/月，开发期全程使用 `AVIATIONSTACK_USE_FIXTURE=1`
- 当前深度支持机场：**DOH**（多哈哈马德）；其他机场支持基础转机判断
- 签证信息来自白名单 curated 数据，不保证实时准确，始终参考免责声明
- 分享链接 24 小时后过期（diskcache TTL），可通过重新调用 `/v1/plan` 刷新
