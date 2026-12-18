# 每日流程手册 · Daily Routine

本文是 `SKILL.md`「工作流程 A」的逐步细节。目标是**每天 15～25 分钟**完成一轮增量，知识库稳定变厚而不是膨胀。

## 0. 开始前

```bash
python3 scripts/evolve.py sources      # 看哪些来源有 feed、哪些要 agent 浏览、上次抓取状态
python3 scripts/evolve.py stats        # 目录条数、inbox 待提炼数
```

## 1. 机器抓取（1 分钟）

```bash
python3 scripts/evolve.py fetch        # 需要预览时加 --dry-run
```

- RSS / Atom：直接解析，新条目进 inbox
- sitemap 有 `lastmod`：只取 7 天内的条目；`sources.json` 的 `pattern` 过滤掉本地化与导航页
- sitemap 无 `lastmod`（60fps、boardui、bencho 部分）：首次运行把全部 URL 记为本地基线（`data/baselines/`，不入库），之后把不在基线里的 URL 视为新增
- 失败不影响其他来源；连续失败的来源改为 agent 浏览

## 2. Agent 浏览（8～12 分钟）

优先级：**没有机器可读源的来源先看**（`shadertoy`、`transitions`、`beui`），再按 `sources.json` 的 `priority` 轮换有 feed 但需要补充信息的来源。每天最多 6 个来源，每个来源 3～5 条。

每个来源的入口与提取要点（完整字段见 `sources.json` 的 `extract`）：

| 来源 | 浏览入口 | 提取什么 | 写入命令示例 |
|------|---------|---------|-------------|
| awwwards | `/elements/`（46 类模式） | 模式名、站点、动作叙事标题 | `add --source awwwards --kind pattern --title "Boot: false becomes true" --url … --tags "loading,narrative"` |
| godly（Recent） | `recent.design/` | 「{主题}+{控件}+{效果}」命名、作者、品牌 | `add --source godly --kind motion --title "Mood-Reactive Border Beam" --url … --tags "border,beam"` |
| scrolltide | `/components`、`/shaders`（周五看 `/templates`） | 名称、分类标签、一句话描述、Free/Premium | `add --source scrolltide --kind component --title "Rime" --url … --tags "card,glass,frost"` |
| 60fps | `/shots/filter/new` | 「{App} {Element} {Effect}」命名 → 五维标签 | `add --source 60fps --kind motion --title "…" --url … --tags "onboarding,3d,mascot"` |
| 21st-dev | `/community/components/newest`、`/popular` | 名称、作者、分类、一句话效果、安装命令 | `add --source 21st-dev --kind component --title "…" --url … --tags "hero,liquid-metal"` |
| aceternity | `/changelog` | 名称、分类、效果、安装命令 | `add --source aceternity --kind component …` |
| magicui | `/docs/components`（New 标） | 名称、分类、效果、安装命令 | `add --source magicui --kind component …` |
| threejs | 首页项目墙、`/examples/` | 新版本要点、精选项目、示例名 | `add --source threejs --kind release …` |
| shadertoy | `results?sort=newest`、`/playlist/featured`（需浏览器） | shader 名、作者、效果、pass 结构 | `add --source shadertoy --kind shader …` |
| lovable | `/templates`、`docs.lovable.dev/changelog` | 模板名、分类、一句话；新功能 | `add --source lovable --kind template …` |
| boardui | `/components`、`/templates` | 名称、分类、效果、安装命令 | `add --source boardui --kind component …` |
| kobra | `/components`、`/llms.txt` | 名称、分类、一句话隐喻、Free/Pro | `add --source kobra --kind component …` |
| uiarc | `/llms.txt`、`/components/button` 侧栏索引 | 名称、Free/Pro、动效参数 | `add --source uiarc --kind component …` |
| evilcharts | `/llms.txt`、`/docs` | 图表类型、视觉变体 | `add --source evilcharts --kind chart …` |
| transitions | `/library.html`、`/community.html`（需浏览器） | 动效名、触发、技法、Free/Pro | `add --source transitions --kind motion …` |
| beui | `/components/motion`（New 标） | 名称、分类、效果、声音 / 键盘支持 | `add --source beui --kind component …` |
| affectui | `/llms.txt`、`/components` | 名称、分类、效果、Free/Pro | `add --source affectui --kind component …` |
| bencho | `/llms.txt`、`/finds` | 名称、一句话物理隐喻 | `add --source bencho --kind component …` |

规则：

- 标题、链接、作者以页面为准；页面没写的字段不要猜
- 只保存链接与一句话描述，不复制代码、不复制大段文案
- Recent 的 robots 声明 `ai-train=no, use=reference`：只做参考引用

## 3. 提炼 promote（5 分钟）

从 inbox 挑 3～5 条最值得借鉴的（标准：有明确手法、可迁移到常见项目、来源可靠），必要时打开详情页补全字段：

```bash
python3 scripts/evolve.py promote --no 12 --domain components \
  --keywords "card, spotlight, hover, mask, 聚光灯" \
  --category Card --stack "React + Tailwind" \
  --techniques "径向渐变遮罩跟随光标，悬停才点亮内容" \
  --install "npx shadcn@latest add …" --access "MIT"
```

- `--keywords` 必填：中英混写 3～8 个，包含元素名、效果名、触发方式
- 目录取舍：能装进项目的 → `components`；讲的是手法与触发 → `motion`；GLSL / WebGL / 3D → `shaders`；图表 → `charts`；页面级 → `inspiration`；讲怎么写提示词 → `prompts`
- 提炼后 inbox 行自动标为 `curated`；低价值条目可跳过（留在 inbox，不删除）

## 4. 蒸馏 learn（3 分钟）

把今天的发现归纳成 1～3 条**可执行**的洞察，每条回答「做法是什么 + 为什么有效 + 出处」：

```bash
python3 scripts/evolve.py learn \
  --pattern "AI 卡片的边框用一段高光沿边框循环（遮罩 + motion），而不是静态发光" \
  --why "静态边框没有活着的感觉；Border Beam 已是 AI 产品卡片的公认语言" \
  --source magicui --url https://magicui.design/docs/components/border-beam --category 动效
python3 scripts/evolve.py journal --note "今日观察：3 个来源同时出现液态金属 / 玻璃材质的按钮"
```

反例（不要写）：「要多留白」「配色要高级」「动效要丝滑」。
正例：「toast 入场上浮 8px + fade + 轻微 scale，退出只做 120ms fade」。

## 5. 汇总与日报（1 分钟）

```bash
python3 scripts/evolve.py summary      # 更新 data/catalog-summary.json
python3 scripts/evolve.py stats
```

然后按 `SKILL.md`「输出规范」写日报：增量、今日洞察、今日推荐 3 条、应用建议。

## 每周 / 每月

- 每周五：Scrolltide fresh drops，重点看 `/templates`
- 每月：通读 `playbook.csv` 中 Origin = learned 的行与 `journal.md`，合并重复经验为 Origin = distilled 的规则；检查 `sources.json` 里是否有来源改版（如 godly → Recent）、feed 失效

## 定时

```bash
# 系统 cron 只能做机器抓取
0 9 * * * cd /path/to/skills/design-evolution/scripts && python3 evolve.py fetch
```

Agent 浏览与提炼需要会话：用 Claude Code / Factory Droid 的定时任务，每天执行提示词「用 design-evolution 执行今日增量，并输出设计日报」。
