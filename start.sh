#!/bin/bash
# FlyAI Transit — 一键启动（后端 API + 前端 + 自动打开浏览器）
# 用法：
#   ./start.sh          → fixture 模式（不消耗 API 配额）
#   ./start.sh --live   → 真实 API 模式（调用 aviationstack）

set -e
DIR="$(cd "$(dirname "$0")" && pwd)"

# 解析参数
USE_FIXTURE=1
if [ "$1" = "--live" ]; then
  USE_FIXTURE=0
  echo "🔴 真实 API 模式 — 将消耗 aviationstack 配额"
else
  echo "🟢 Fixture 模式 — 使用本地测试数据"
fi

# 清理旧进程
cleanup() {
  echo ""
  echo "正在关闭服务..."
  kill $API_PID $WEB_PID 2>/dev/null
  exit 0
}
trap cleanup INT TERM

# 1. 启动后端 API（端口 8000）
echo "▸ 启动后端 API (port 8000)..."
cd "$DIR"
source .venv/bin/activate
AVIATIONSTACK_USE_FIXTURE=$USE_FIXTURE uvicorn app.api:app --port 8000 --reload &
API_PID=$!

# 等 API 就绪
for i in $(seq 1 15); do
  if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "  ✓ API 就绪"
    break
  fi
  sleep 1
done

# 2. 启动前端（端口 3847）
echo "▸ 启动前端 (port 3847)..."
cd "$DIR/web/share"
pnpm dev --port 3847 &
WEB_PID=$!
sleep 3

# 3. 自动打开浏览器
echo ""
echo "════════════════════════════════════════"
echo "  FlyAI Transit 已启动"
echo ""
echo "  中转指引  → http://localhost:3847/plan/doh-demo"
echo "  延误指引  → http://localhost:3847/plan/doh-delay-demo"
echo "  后端 API  → http://localhost:8000/docs"
echo ""
echo "  按 Ctrl+C 关闭所有服务"
echo "════════════════════════════════════════"
echo ""
open "http://localhost:3847/plan/doh-demo"

# 保持运行
wait
