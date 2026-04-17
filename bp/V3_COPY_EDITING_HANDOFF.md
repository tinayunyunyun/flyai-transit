# FlyAI Transit BP v3 — 文案终版调整 Handoff Prompt

> 复制下方 prompt 到新会话，用于 BP v3 的文案精打磨。

---

## Prompt（复制即用）

```
# FlyAI Transit 商业计划书 v3 — 文案终版调整

## 项目背景

FlyAI Transit 是一款面向中国出境旅客的国际机场中转智能助手。产品定位："给首次中转的中国旅客，一个诚实、可视、可分享的国际中转行动方案"。

### 产品核心特性
- **双模式**：常规模式(Mode A, 6模块完整指引) + 延误应急模式(Mode B, 4模块紧急响应)
- **信任架构**：四级决策流（硬规则 → 实时API → 经验语料 → 兜底），签证严禁 LLM 自由发挥
- **Source Badge**：每条输出标注 🟢规则 / 🟡经验 / ⚪未知
- **技术栈**：Python FastAPI 后端 + Next.js 14 前端 + CLI (pipx)
- **当前状态**：S3.2 已交付，pytest 338 passed，双模式前后端完整
- **Phase 1 机场**：DOH 多哈哈马德国际机场（555行深度知识库）

### 市场数据
- 1.8 亿年出境人次
- 44% 远程航班经由中转
- 市面中文可视化中转产品：0

### 开发方法
- AI-native 全栈产品，非程序员 + Claude Code 驱动
- 多会话 DAG 编排（Opus 架构 → Sonnet 实现 → Haiku 文档）
- $2.60 AI 开发成本，5h 墙钟时间
- 338 tests passed

### 商业路径
中转指引(信任) → 导购(流量) → 交易(收入)
Phase 1 MVP 3～7天 → Phase 2 Tier-1 5机场 → Phase 3 飞猪API对接 → Phase 4 平台

---

## 你的任务

对 `bp/flyai-transit-bp-v3.html` 进行**文案终版打磨**。这是一个 1296 行的单文件 HTML scroll-snap 商业计划书，包含 11 页（slide-0 到 slide-10）。

### 文件位置
`/Users/yunzhi/Workspace/03_Sandbox/flyai bb/flyai-transit/bp/flyai-transit-bp-v3.html`

### BP v3 当前结构（11 页）

| 页 | ID | 主题 | 内容概要 |
|---|-----|------|---------|
| 00 | slide-0 | 封面 | "FlyAI Transit", 副标题"给首次中转的中国旅客...", 3项 meta |
| 01 | slide-1 | 市场+痛点 | 合并页：3 stat cards (1.8亿/44%/0) + 3 pain cards (碎片/幻觉/空白) |
| 02 | slide-2 | 用户故事 | Before/After 叙事（4步焦虑 vs 4步安心），标题"买完机票之后" |
| 03 | slide-3 | 产品定位 | 诚实/可视/可分享 3卡 + CLI 命令 + 8格 MVP chip grid |
| 04 | slide-4 | 双模式 Demo | Mode A (常规6模块) + Mode B (延误4模块) 并排 demo frame |
| 05 | slide-5 | 信任架构 | 4层彩色漏斗 + 代码流程框 + 签证/经验解释卡 |
| 06 | slide-6 | 地理战略 | SVG 世界地图 + DOH 3数据卡 (96h/5 Concourse/No.1) |
| 07 | slide-7 | 护城河+实证 | 3 moat cards + 2 traction stats (338/77→100%) + Before/After |
| 08 | slide-8 | Vibe 工程 | DAG 编排图 + 效率 bar chart + 对比表 + 核心洞察 callout |
| 09 | slide-9 | 商业路径 | 价值链 flow + 4阶段 timeline + 飞猪战略价值 + 传播飞轮 |
| 10 | slide-10 | 总结 | 核心数字5行 + 为什么是现在5点 + 商业路径总结 + "Ready to ship." |

### 视觉系统（不需要改，仅供理解上下文）
- 配色：Indigo (#4F46E5) / Gold (#F59E0B) / Green (#059669)
- 字体：Poppins (标题) + Inter (正文) + Noto Sans SC (中文)
- 动效：56 个 reveal 入场动画 + 3 个数字递增 + 进度条 + 封面 shimmer
- 卡片：毛玻璃效果 + 分层阴影
- 布局：scroll-snap 纵向翻页，键盘方向键/Space/PgUp/PgDn 控制

### 打磨方向

1. **措辞精准度**：去掉冗余修饰词，每个句子有一个明确的信息点
2. **节奏感**：标题要短要猛（<15字），副标题提供上下文，正文不超过 3 行
3. **说服力**：数据优先，少用形容词，用对比代替描述
4. **一致性**：确保同一概念全文用同一表述（如"中转"不要混用"转机"）
5. **去重复**：检查全文是否有重复出现的短语/数据，每个关键数据只出现一次
6. **口语化改写**：chip grid 里的问题用旅客自然会问的方式表达
7. **结尾力度**：总结页的"为什么是现在"每条要有 punch

### 注意事项
- **只改文案**，不改 CSS / JavaScript / HTML 结构
- **保留所有 class 名和 ID**，只改 text content
- v3 文件直接编辑，不另存新文件
- 如果发现某个数据不确定准确性，用 `<!-- TODO: 确认xxx -->` 标注

### 预览方式
```bash
# 在项目根目录 flyai-transit/
# launch.json 已配置 bp-preview
# 或直接：
cd bp && python3 -m http.server 3849
# 浏览器打开 http://localhost:3849/flyai-transit-bp-v3.html
# 键盘方向键翻页
```

### 参考文件
- 产品 demo 最终版：`web/visual-tuning/transit-demoV4.html` / `delay-demoV4.html`
- 项目完整计划：`plan/plan-mossy-drifting-lecun.html`
- 黑客松项目介绍：`docs/HACKATHON_PROJECT_INTRO.md`
- 业务规则文档：`docs/SPEC.md`
- API 文档：`docs/API.md`
```

---

## 补充说明

以上 prompt 包含了完成文案调整所需的全部上下文：
- 产品背景（特性、数据、技术栈）
- BP 结构（11 页逐页说明）
- 视觉系统（仅供理解，不需要改）
- 打磨方向（7 条具体指引）
- 注意事项（4 条红线）
- 预览方式 + 参考文件路径

新会话无需读任何额外文件即可开始工作。
