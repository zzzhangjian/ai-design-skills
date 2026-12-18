---
name: skills
description: >-
  Capability manifest for the ai-design-skills collection. Declares what an agent equipped with
  these skills can do: end-to-end UI/UX design (ui-ux-design), evidence-based interface review
  and code fixes (ui-ux-review), a daily self-evolving design knowledge base (design-evolution),
  and the combined warm-up -> design -> review -> learn pipeline. Use when the user asks what
  this project can do, which capability fits a task, or wants the capabilities combined into one
  workflow. This file routes and sequences; the named skills do the actual work.
---

# AI Design Skills — 智能体设计能力总览

本文件向 agent 声明：装备本技能集后你具备哪些能力、每个能力怎么用、能力之间如何衔接。具体执行由各子技能承担，本文件负责判断与调度。

## 智能体能力 · Agent Capabilities

装备本技能集后，agent 具备四项能力。

### 能力 1 · 端到端界面设计（[`ui-ux-design`](./ui-ux-design/SKILL.md)）

从一句话需求走到可直接开发的方案，而不是泛泛的设计建议：

- **输入**：需求描述、参考截图、现有技术栈、品牌资料任选；什么都没有也能靠不超过 3 个的澄清问题起步
- **过程**：明确需求 → 信息架构与 ASCII 线框 → 配色 / 字体 / 间距给具体数值 → 组件与全状态（hover / focus / disabled / loading / empty / error）→ 响应式与 WCAG 2.1 AA 基线
- **产出**：设计 token（CSS 变量、Tailwind `theme.extend`）、组件规格表（变体 × 状态 × 尺寸）、实现建议、设计决策说明
- **边界**：不做品牌 VI（Logo / VI），不产出 `.fig` 源文件

### 能力 2 · 评审与修复现有界面（[`ui-ux-review`](./ui-ux-review/SKILL.md)）

对已存在的界面做有证据、可执行的系统体检：

- **输入**：截图 / 源码 / URL / 文字描述，任一即可开始
- **过程**：8 个维度逐项检查——可用性与流程、信息层级与视觉、文案、表单与转化、响应式与跨端、无障碍、反馈与状态、性能感知；对照 Nielsen 十大启发式与 WCAG 条目
- **产出**：总体评价 + P0–P3 分级问题清单（每条含位置、证据、影响、具体改法）+ 修改顺序与工作量预估
- **独有能力 · 修复模式**：用户确认后直接修改代码，逐项对应清单，不顺手重构无关代码

### 能力 3 · 自进化设计知识库（[`design-evolution`](./design-evolution/SKILL.md)）

本项目的差异化能力：知识库不是静态文档，而是随使用变厚的本地资产。

- **现状**：18 个设计来源（Awwwards、Recent/Godly、60fps.design、Scrolltide、21st.dev、Aceternity、Magic UI、Three.js、Shadertoy 等），430 条种子条目，覆盖灵感 / 组件 / 动效 / 着色器 / 图表 / 提示词 / 经验 7 个领域目录
- **检索**：`python3 <skill-dir>/scripts/search.py "<关键词>" [--domain 目录] [--source 来源] [--json]`，2～5 个关键词按意图检索；0 结果时如实说明并回退通用建议，不编造
- **进化**：`evolve.py fetch`（RSS / sitemap 增量 → 收件箱）→ agent 浏览无机器源的站点补充 → `promote` 提炼进领域目录 → `learn` 蒸馏成经验规则 → `summary` + 设计日报；每日一轮，越用越准
- **边界**：只存链接、名称、一句话描述与经验；不复制受版权保护内容，遵守站点 robots

### 能力 4 · 设计闭环（能力组合，默认路径）

单项能力各自有效，串成闭环是本技能集的完整价值，知识随每次任务沉淀：

```
design-evolution 热身      检索 2～3 个可借鉴的具体手法
        ↓  关键词 + 手法 + 出处
ui-ux-design 完成设计      手法落进方案，输出标注借鉴来源
        ↓  设计产出 / 实现
ui-ux-review 走查          P0–P3 问题清单，确认后修复
        ↓  有效结论
design-evolution learn     沉淀进 playbook，下次检索更强
```

## 适用场景 · When to Apply

- 用户问「这个项目能做什么 / 你有哪些设计能力」——按「智能体能力」作答
- 请求落在单一能力内——直接进入对应子技能
- 请求横跨多阶段（设计 + 检查、评审后沉淀经验）——按「能力 4」排序衔接

不适用：本文件不做设计、评审或检索本身；需求明确时不要经由本文件绕一圈。

## 输入 · Inputs

| 输入 | 路由 |
|---|---|
| 明确的设计 / 评审 / 更新请求 | 直接转到对应子技能，不在本层加工 |
| 横跨多阶段的任务（如「设计完再帮我检查」） | 按「能力 4」顺序执行 |
| 模糊或歧义的请求 | 按「路由规则」判断；仍无法判断时最多问 1 个澄清问题 |

## 工作流程 · Workflow

路由规则：

| 请求特征 | 进入 | 说明 |
|---|---|---|
| 新界面、改版、要 token / 配色 / 组件规格 | `ui-ux-design` | 设计前先做知识库热身 |
| 已有界面找问题、要求直接改 | `ui-ux-review` | 截图 / 代码 / URL 任一即可 |
| 「更新知识库」「今日灵感」「evolve」 | `design-evolution` | 输出设计日报 |
| 任何设计任务开始前 | `design-evolution` 热身 | 产出 2～3 个手法 + 借鉴出处 |
| 完整闭环 | 按「能力 4」顺序 | 每阶段产出作为下一阶段输入 |

组合执行时显式传递阶段产物：热身的关键词与手法清单 → 设计的输入；设计的 token 与实现 → 评审的对象；评审的有效结论 → `learn` 的素材。

## 输出规范 · Output Formats

- 回答「这个项目能做什么」：按「智能体能力」逐项说明，每项附一个典型提问
- 路由时：一句话说明选了哪个能力、为什么（例如「这是改版请求，进入 ui-ux-design，并先做知识库热身」）
- 组合执行：按顺序列出阶段、每阶段调用的技能与关键产出；用户能随时看到进行到哪一步
- 不在本层复制子技能的输出格式，具体交付物以子技能的输出规范为准

## 质量清单 · Quality Checklist

- [ ] 选中的是最具体的能力，而不是用本文件替代子技能干活
- [ ] 说明了选择理由，用户能预期接下来发生什么
- [ ] 阶段之间真实传递了输入（热身关键词 → 设计输入；评审结论 → `learn`）
- [ ] 组合流程没有跳过热身（设计任务默认先检索知识库）
- [ ] 回答能力询问时基于本文件事实（18 源、430 条种子、8 维度评审），没有夸大
- [ ] 子技能报告 0 结果时，如实说明是通用默认建议而非知识库数据
