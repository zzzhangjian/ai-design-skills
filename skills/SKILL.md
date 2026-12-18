---
name: skills
description: >-
  Index and router for the ai-design-skills collection: ui-ux-design (design new or
  redesigned interfaces), ui-ux-review (audit and fix existing interfaces), and
  design-evolution (daily self-evolving design knowledge base). Use when the user asks
  what design skills are available, asks which skill fits a task, or wants the skills
  combined into one workflow (warm up with the knowledge base, design, then review).
  This skill only routes and sequences the sub-skills; the actual work happens there.
---

# AI Design Skills — 总览与调度

本仓库三个技能的汇总索引与调度入口。本文件不执行具体设计工作：它的职责是判断该用哪个技能、按什么顺序组合，然后把工作交给对应技能。

## 技能一览

| 技能 | 职责 | 何时触发 | 关键产物 |
|---|---|---|---|
| [`ui-ux-design`](./ui-ux-design/SKILL.md) | 从需求到可开发的界面设计方案 | 「设计一个…」「重构 / 改版…」 | ASCII 线框、设计 token（CSS 变量 / Tailwind）、组件规格表 |
| [`ui-ux-review`](./ui-ux-review/SKILL.md) | 评审现有界面，产出可执行优化清单 | 「帮我看看哪里可以优化」「上线前走查」 | P0–P3 问题清单 + 修改方案；确认后可进修复模式改代码 |
| [`design-evolution`](./design-evolution/SKILL.md) | 每日增量的设计知识库；设计前检索可借鉴手法 | 「更新设计知识库」「今日灵感」；任何设计任务开始前 | 设计日报；组件 / 动效 / 图表 / 着色器等具体手法与出处 |

## 推荐组合 · Combined Workflows

**完整设计任务**（质量最高的默认路径）：

1. `design-evolution` 工作流程 B（设计前热身）：提取任务关键词，检索 2～3 个可借鉴手法
2. `ui-ux-design`：把检索到的手法作为视觉方向输入，完成设计并在输出中标注借鉴来源
3. （可选）`ui-ux-review`：对设计产出或实现走查
4. 复盘：评审得出的有效结论用 `design-evolution` 的 `learn` 沉淀进 playbook

**每日维护**：`design-evolution` 工作流程 A，输出设计日报。

**快速优化现有界面**：`ui-ux-review` 单独使用，确认后进修复模式。

## 适用场景 · When to Apply

- 用户问「你有哪些设计技能 / 这些技能分别做什么」
- 请求横跨多个技能，需要排序与衔接（先热身、再设计、后评审）
- 用户描述模糊，需要先判断最合适的技能再进入

不适用：需求明确时直接进入对应子技能，不要经由本文件绕一圈；本文件不做设计、评审或检索本身。

## 输入 · Inputs

| 输入 | 路由 |
|---|---|
| 明确的设计 / 评审 / 更新请求 | 直接转到对应技能，不在本层加工 |
| 横跨多阶段的任务（如「设计完再帮我检查」） | 按「推荐组合」排序执行 |
| 模糊或歧义的请求 | 按「路由规则」判断；仍无法判断时最多问 1 个澄清问题 |

## 工作流程 · Workflow

路由规则：

| 请求特征 | 进入 | 说明 |
|---|---|---|
| 新界面、改版、要 token / 配色 / 组件规格 | `ui-ux-design` | 设计前先做 `design-evolution` 热身 |
| 已有界面找问题、要求直接改 | `ui-ux-review` | 截图 / 代码 / URL 任一即可开始 |
| 「更新知识库」「今日灵感」「evolve」 | `design-evolution` | 输出设计日报 |
| 任何设计任务开始前 | `design-evolution` 热身（工作流程 B） | 产出 2～3 个手法 + 借鉴出处 |
| 完整闭环（设计 → 评审 → 沉淀经验） | 按「推荐组合」顺序 | 每阶段产出作为下一阶段输入 |

## 输出规范 · Output Formats

- 回答「有哪些技能」：给出「技能一览」表，每个技能附一个典型提问
- 路由时：一句话说明选了哪个技能、为什么（例如「这是一个改版请求，进入 ui-ux-design，并先做知识库热身」）
- 组合执行：按顺序列出阶段、每阶段调用的技能与关键产出；阶段之间显式传递输入（热身的关键词列表、设计的 token、评审的 P0 项）
- 不在本层复制子技能的输出格式

## 质量清单 · Quality Checklist

- [ ] 选中的是最具体的技能，而不是用本文件替代它干活
- [ ] 说明了选择理由，用户能预期接下来发生什么
- [ ] 阶段之间真实传递了输入（热身关键词 → 设计输入；评审结论 → `learn`）
- [ ] 组合流程没有跳过热身（设计任务默认先检索知识库）
- [ ] 子技能报告 0 结果时，如实说明是通用默认建议而非知识库数据
