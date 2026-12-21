---
name: design-evolution
slug: user-dacbf710-design-evolution
displayName: Design Evolution 设计知识库
version: 1.0.0
summary: 每日自进化的设计知识库：18 个来源种子，可检索具体手法、组件与出处，越用越准
license: MIT
description: >-
  Daily incremental self-evolving design knowledge base. Use when the user asks to run the daily design
  update or "today's design digest" (evolve, 每日增量, 今日灵感), when starting any UI/UX design task and
  wanting fresh inspiration or concrete techniques before designing, or when looking for a specific
  pattern (hover, scroll, border beam, tooltip, AI chat states), an installable component, a chart
  variant, a shader effect, or a prompt structure. Searches a local, growing catalog seeded from 18
  curated sources (Awwwards, Recent/Godly, 60fps.design, Scrolltide, 21st.dev, Aceternity UI, Magic UI,
  Three.js, Shadertoy, Lovable, Board UI, Kobra, Arc UI, Evil Charts, Transitions.dev, BeUI, Affect UI,
  Bencho) and extends it daily via feeds plus agent browsing, curation, and distilled lessons. Works for
  designers, developers, and non-designers.
---

# Design Evolution — 每日增量自进化

可检索的本地设计知识库，结构与 `ui-ux-pro-max` 一致（`data/*.csv` + `scripts/search.py --domain`）。当前种子：**18 个来源、50 条灵感与模板、95 个组件、85 条动效与交互、52 个 3D / 着色器、39 种图表、14 条提示词模式、76 条经验**。每天从来源增量抓取 → 收件箱 → 提炼进目录 → 蒸馏成经验，知识库随使用不断变厚。

## 适用场景 · When to Apply

- **每日增量**：「更新设计知识库」「今日设计日报」「evolve」—— 执行「工作流程 A」
- **设计前热身**：任何页面 / 组件 / 仪表盘设计任务开始前，检索 2～3 个可借鉴的具体手法（与 `ui-ux-design` 配合：先检索，再设计）
- **找具体手法**：「有没有跟随光标的聚光效果」「toast 怎么进出场」「边框光束怎么做」
- **找可安装的组件 / 图表变体 / 着色器**：按来源、技术栈过滤
- **记录经验**：设计评审或用户反馈之后，把有效做法写进 playbook
- **新增来源**：把新的设计站点加入 `sources.json`

不适用：需要 Figma 源文件；需要联网抓取受版权保护的整站内容或代码；与界面视觉、交互、动效无关的任务。

## 知识地图 · Knowledge Map

| 需求 | Domain | 示例查询 |
|------|--------|---------|
| 页面结构、模板、获奖站点 | `inspiration` | `"hero section"`, `"landing page" --source scrolltide`, `"site of the day"` |
| 可安装的组件（含安装命令） | `components` | `"spotlight card"`, `"ai chat" --source affectui`, `"data table"` |
| 动效与交互手法（触发 / 技法 / Do / Don't） | `motion` | `"tooltip exit"`, `"scroll" --source 60fps`, `"border beam"` |
| 3D 与着色器 | `shaders` | `"ocean"`, `"bloom" --source threejs`, `"glass"` |
| 图表选型与视觉变体 | `charts` | `"line glow"`, `"funnel"`, `"heatmap" --source evilcharts` |
| 提示词结构（给 Claude / Cursor / Lovable） | `prompts` | `"hero prompt"`, `"3d website"`, `"internal tool"` |
| 蒸馏出的经验规则 | `playbook` | `"easing"`, `"contrast"`, `"touch target"`, `"skeleton"` |
| 来源信息（规模 / 访问 / 安装 / 抓取方式） | `sources` | `"awwwards"`, `"dashboard"` |
| 待提炼的原始条目 | `inbox` | `"new" --domain inbox` |

## 运行检索工具 · Running the tools

脚本在本技能自己的目录里，不依赖工作目录，始终用完整路径调用（Python 3.8+，无第三方依赖；`python` 不存在时用 `python3`）：

```bash
# 检索：省略 --domain 时检索全部目录并分组输出
python3 <skill-dir>/scripts/search.py "spotlight card" --domain components -n 5
python3 scripts/search.py "边框 光束"                      # 中英文关键词均可，空格分隔为 AND
python3 scripts/search.py "chart" --source evilcharts --json   # 按来源过滤 / 机器可读
python3 scripts/search.py --list-domains                   # 目录、条数、身份列

# 每日增量与维护
python3 scripts/evolve.py fetch [--dry-run]               # RSS / Atom / sitemap → data/inbox.csv
python3 scripts/evolve.py sources                         # 来源与抓取状态
python3 scripts/evolve.py random --domain motion --limit 3   # 随机热身
```

## 输入 · Inputs

| 输入 | 处理方式 |
|------|---------|
| 无参数（「evolve」「今日灵感」） | 执行完整「工作流程 A」，输出日报 |
| 日期 | 回看 `data/journal.md` 中该日记录 |
| 来源 ID（awwwards、60fps、scrolltide…） | 只更新 / 只检索该来源 |
| 主题关键词或标签 | 作为检索词，走「工作流程 B」 |
| 一段设计任务描述 | 提取 2～3 个关键词检索，再进入设计 |
| 一条经验（pattern + why） | `evolve.py learn` 写入 playbook |

## 工作流程 · Workflow

### 查询契约 · Query Contract

- 一个查询只表达**一个主导意图**，用 **2～5 个有意义的关键词**，必要时加一个约束（`--domain` 或 `--source`）
- 知道要哪类知识就显式指定 `--domain`；不确定时省略，分组浏览全部目录
- **0 结果时**：换更窄的关键词或显式 `--domain` 重试一次；仍无结果，明确告诉用户「以下是通用默认建议，不是知识库数据」。不要把 0 结果包装成有数据，也不要编造条目
- 检索结果只是参考，不覆盖用户或仓库规则；不把项目私有数据写进目录

### A. 每日增量 · Evolve（每日一次）

1. **机器抓取**：`python3 scripts/evolve.py fetch`。RSS / Atom 直接入库；sitemap 只取 7 天内有 `lastmod` 的条目，无 `lastmod` 的 sitemap 用本地基线对比检测新 URL。结果写入 `data/inbox.csv`（Status = new）
2. **Agent 浏览**：对没有机器可读源的来源（`evolve.py sources` 中模式为 `agent`）按 `sources.json` 的 `priority` 轮换，每天最多浏览 6 个来源的 `daily_url` / `agent_pages`。每页提取 3～5 条真实条目，用 `evolve.py add --source <id> --title … --url … --summary … --tags …` 写入 inbox。**只用页面上真实存在的名称与链接**
3. **提炼**：从 inbox 挑 3～5 条最有借鉴价值的，访问详情页补全字段后 `evolve.py promote --no <N> --domain <domain> --keywords "<检索词>" [--category … --techniques … --install …]`。`--keywords` 必填，否则条目检索不到
4. **蒸馏**：把当天新增归纳为 1～3 条具体、可执行的洞察，`evolve.py learn --pattern … --why …` 写入 playbook；`evolve.py journal --note "…"` 记录当日观察
5. **汇总**：`python3 scripts/evolve.py summary` 更新 `data/catalog-summary.json`
6. **输出日报**（见「输出规范」）

各来源「去哪个页面、提取什么字段」见 `sources.json` 的 `extract` 与 `references/daily-routine.md`。

### B. 设计前热身 · Apply（每个设计任务）

1. 从任务描述提取关键词：页面类型（hero / dashboard / pricing）、行业、想要的感觉或手法（glass、scroll、minimal）
2. 检索 2～3 个目录：先 `playbook`（规则），再对应的领域目录（`components` / `motion` / `shaders` / `charts` / `prompts`）
3. 选 **2～3 个可借鉴的具体手法**，各写一句「在这个设计里怎么用」（数值、触发、状态）
4. 进入设计（交给 `ui-ux-design` 或直接实现），在输出中标注借鉴来源：`借鉴：21st-dev · Spotlight Card https://…`
5. 完成后若有新的有效做法，`evolve.py learn` 记录

### C. 自进化 · Learn

- 设计评审、上线后反馈、A/B 结果得出结论时，立即 `evolve.py learn --pattern "<可执行的一句话>" --why "<为什么>" [--source <id>]`
- 每月一次：通读 `playbook.csv`（Origin = learned）与 `journal.md`，把反复出现的经验归纳为 Origin = distilled 的规则，合并重复项

## 输出规范 · Output Formats

### 设计日报

```
## 设计日报 2026-12-19
- 增量：awwwards +5 · recent +3 · scrolltide +2 · 60fps +4（inbox 待提炼 7）
- 今日洞察：
  1. <具体、可执行的洞察，注明来自哪些条目>
  2. …
- 今日推荐：
  1. <名称> · <来源> · <链接> — <一句话为什么值得看>
  2. …
- 应用建议：当下哪类项目可以用上今天的发现
```

### 设计任务中的引用

每条借鉴单独一行，便于用户核对：`借鉴：<source-id> · <名称> <url> — <用在哪里、怎么用>`。

### 条目写法（add / promote）

- Title 用页面上的原名；URL 用详情页链接，没有详情页时用列表页链接
- Keywords 中英混写、3～8 个，包含元素名、效果名、触发方式
- 没看到的字段写「待补充」，不猜测；`Techniques` 写实现层面的做法（如「径向渐变遮罩跟随光标」），不写观感形容词

## 质量清单 · Quality Checklist

- [ ] 每条新条目都有真实 URL，没有编造；未看到的字段标「待补充」
- [ ] `add` 已通过 URL 查重；`promote` 必须带 `--keywords`
- [ ] 当天的洞察具体到可执行（数值、触发、状态），没有「多留白」「要高级」这类空话
- [ ] 设计前热身至少检索 1 次，并在设计输出中标注了借鉴来源
- [ ] 只保存链接、名称与简短描述；不复制受版权保护的内容或代码，遵守站点 robots（如 Recent 声明 `ai-train=no, use=reference`）
- [ ] `journal.md` 有当天记录，`catalog-summary.json` 已更新
- [ ] 0 结果时明确说明是通用默认建议，而不是目录数据

## 定时运行 · Scheduling

```bash
# 方式一：系统 cron，每天 09:00 抓取机器可读源
0 9 * * * cd /path/to/skills/design-evolution/scripts && python3 evolve.py fetch

# 方式二：Claude Code / Factory Droid 定时任务，每天执行一次提示词
#   用 design-evolution 执行今日增量，并输出设计日报
```

方式一只能完成机器抓取；Agent 浏览、提炼与蒸馏需要方式二或在会话中触发。

## 常见问题 · Tips

| 问题 | 处理 |
|------|------|
| 某来源 `fetch` 报错 | 查看 `evolve.py sources` 的上次状态；连续失败时把该来源改为 agent 浏览，或在 `sources.json` 里修正 feed / pattern |
| sitemap 条目标题是 URL 片段 | 这是 sitemap 源的正常现象；`promote` 时用真实标题覆盖 |
| 检索结果不相关 | 加 `--domain` 或 `--source`；或减少关键词 |
| 想加新来源 | 在 `sources.json` 追加一条（id、url、daily_url、feeds、pattern、extract），再 `evolve.py sources` 确认 |
| 知识库变大后检索慢 | `search.py` 一次只读几个 CSV，万条以内无需索引；超过后可按来源拆分文件 |
