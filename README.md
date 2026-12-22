# AI Design Skills

> 面向前端设计师、软件开发人员与非专业人士的 UI/UX 设计优化、视频剪辑与音乐音频 AI 技能（Skills）仓库

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

A collection of agent skills for UI/UX design and optimization, video editing, and music/audio, built for frontend designers, developers, and non-designers.

## 这是什么

AI Design Skills 是一组遵循 `SKILL.md` 格式、可被 Claude Code、Codex、OpenCode、Grok、Trae、WorkBuddy、DeepSeek Harness、Factory Droid 等 AI 工具直接调用的技能包。每个技能是一个独立的目录，里面写清楚了"何时使用、按什么流程执行、输出什么"，以及可选的参考资料和脚本。

安装后，你只需要用自然语言提出设计需求，AI 就会按照技能中沉淀的专业流程来完成设计与优化，而不必每次都从零描述该怎么做。

它解决三个问题：

- **设计师**：把反复梳理的设计流程沉淀为可复用的方法，每次都能稳定产出结构化的设计方案
- **开发者**：不懂设计也能得到可落地的配色、字体、间距、组件状态和设计 token，直接写进代码
- **非专业用户**：用日常语言描述想法，就能得到页面结构、视觉方案和可执行的开发说明

## 适用人群

| 人群 | 你可以得到 |
|---|---|
| 前端设计师 | 从需求到设计规范的完整流程；配色、字体、间距、组件状态的系统性方案；可用于走查的设计评审清单 |
| 软件开发人员 | 写代码前先获得可落地的设计方案；直接产出 CSS 变量 / Tailwind 配置；评审并修复现有界面 |
| 非专业人士 | 用日常语言描述想法，就能得到页面结构、视觉方案和实现步骤，不需要任何设计背景 |

## 技能一览

| 技能 | 用途 | 典型提问 |
|---|---|---|
| [`ui-ux-design`](./skills/ui-ux-design/SKILL.md) | 从需求出发设计新界面或重构现有界面：信息架构 → 线框 → 视觉方案 → 组件状态 → 设计 token | "帮我设计一个记账 App 的首页" |
| [`ui-ux-review`](./skills/ui-ux-review/SKILL.md) | 评审截图、代码或线上页面，按 P0–P3 输出可执行的优化清单，确认后可直接修复 | "帮我看看这个登录页哪里可以优化" |
| [`design-evolution`](./skills/design-evolution/SKILL.md) | 每日从 18 个设计站点（Awwwards、Recent/Godly、60fps.design、Scrolltide、21st.dev、Aceternity、Magic UI、Three.js、Shadertoy 等）增量抓取灵感与技法，本地知识库越用越厚；设计前检索可直接借鉴的手法 | "更新设计知识库，出今日日报" |
| [`video-editing`](./skills/video-editing/SKILL.md) | 把直播、播客、访谈等长视频剪成爆点 / 花絮 / 综艺感短视频：响度与场景分析定位高能时刻，内置日韩 / 港台 / 欧美风格手法库，ffmpeg 直接产出成片 | "帮我把这段直播录像剪成 3 条爆点短视频" |
| [`music-audio`](./skills/music-audio/SKILL.md) | 四种情绪预设本地合成 BGM 与音乐片段（调性 / 速度 / seed 可控），给视频做场景对齐配乐与人声 ducking；降噪 / 响度 / 音高 / 格式等音频处理 | "给这个视频配一段轻快的 BGM，说话时自动压低" |

### Roadmap

计划中的技能，欢迎认领：

- `design-system`：从品牌调性生成完整设计系统（色彩、字体阶梯、间距、组件规范）
- `accessibility-audit`：基于 WCAG 2.2 AA 的无障碍审计与修复建议
- `mobile-app-design`：iOS / Android 移动端设计规范与模式库
- `landing-page`：营销落地页的结构、文案与转化优化
- `ux-writing`：界面文案（微文案）写作与优化
- `dashboard-design`：数据看板、图表选型与可视化规范
- `design-to-code`：设计稿到 React / Tailwind 的高保真还原

## 所有技能共同遵循的原则

1. **给具体数值，不给形容词**：颜色写 HEX，字号间距写像素，状态写全，不出现"高端大气""适当留白"
2. **输出可直接执行**：设计 token 可直接复制到项目，评审建议带具体改法
3. **适配三类人群**：同一方案对设计师给规格表，对开发者给代码，对非专业用户给通俗解释
4. **无障碍是基线**：默认满足 WCAG 2.1 AA（对比度、键盘可达、触控目标尺寸等）

## 目录结构

```
ai-design-skills/
├── README.md
├── CONTRIBUTING.md            # 贡献指南与技能编写规范
├── LICENSE
├── skills/                    # 所有技能，每个子目录一个技能
│   ├── README.md              # 技能索引
│   ├── ui-ux-design/
│   │   └── SKILL.md
│   ├── ui-ux-review/
│   │   └── SKILL.md
│   ├── design-evolution/      # 每日增量自进化设计知识库
│   │   ├── SKILL.md
│   │   ├── sources.json       # 18 个来源注册表（feed / 抓取方式 / 提取字段）
│   │   ├── references/        # 每日流程、内容提取指南
│   │   ├── scripts/           # search.py 检索 / evolve.py 增量与维护
│   │   └── data/              # 本地知识库 CSV（运行后持续增长）
│   ├── video-editing/         # 爆点 / 花絮 / 综艺感视频剪辑
│   │   ├── SKILL.md
│   │   ├── references/        # 日韩 / 港台 / 欧美风格手法库
│   │   └── scripts/           # analyze.py 响度 / 静音 / 场景分析
│   ├── music-audio/           # BGM / 音乐片段生成与音频处理
│   │   ├── SKILL.md
│   │   ├── references/        # ffmpeg 音频配方库（全部实测）
│   │   └── scripts/           # bgm.py 本地合成引擎
│   └── ...
└── templates/
    └── skill/                 # 新技能模板
        └── SKILL.md
```

每个技能目录遵循统一约定：

```
skills/<skill-name>/
├── SKILL.md       # 必填：frontmatter（name、description）+ 执行说明
├── references/    # 可选：按需加载的参考资料（规范、模式库、案例）
├── scripts/       # 可选：可执行脚本（校验、生成、检索）
├── data/          # 可选：技能自带或运行产生的数据（如知识库 CSV）
└── assets/        # 可选：模板、图片等静态资源
```

## 快速开始

### 前置要求

- 已安装支持 `SKILL.md` 技能的 AI 工具（见下表）
- Git

### 各工具的技能目录

所有工具读取的都是同一个格式：**一个技能一个目录，目录里有 `SKILL.md`**。差别只在放在哪里：

| 工具 | 用户级（所有项目可用） | 项目级（随仓库共享） | 调用方式 |
|---|---|---|---|
| Claude Code | `~/.claude/skills/` | `<项目>/.claude/skills/` | 按描述自动触发 |
| Factory Droid | `~/.factory/skills/` | `<项目>/.factory/skills/` | 按描述自动触发 |
| Codex（OpenAI） | `~/.agents/skills/` | `<项目根>/.agents/skills/`（从当前目录向上扫描到仓库根） | `$design-evolution`、`/skills` |
| OpenCode | `~/.config/opencode/skills/`（兼容 `~/.claude/skills/`、`~/.agents/skills/`） | `.opencode/skills/`（兼容 `.claude/skills/`、`.agents/skills/`） | 按描述自动触发、`@design-evolution` |
| Grok | `~/.grok/skills/`（自动兼容 `~/.claude/skills/`、`~/.agents/skills/`） | `<项目>/.grok/skills/`（自动兼容 `.claude/skills/`） | 自动触发、`/design-evolution` |
| Trae 国内版 | `~/.trae-cn/skills/` | `<项目>/.trae/skills/`；`.agents/skills/` 需在设置中开启 | `/design-evolution` |
| Trae 国际版 | `~/.trae/skills/` | 同上 | `/design-evolution` |
| WorkBuddy | `~/.workbuddy/skills/` | `<项目>/.workbuddy/skills/` | 按描述自动触发、技能面板 |
| DeepSeek Harness（dsh） | `~/.dsh/skills/`（兼容 `~/.agents/skills/`） | `<项目根>/.dsh/skills/`（兼容 `.agents/skills/`） | 自动触发、`/design-evolution` |

> `~/.agents/skills/` 是多家共用的通用目录：Codex、DeepSeek Harness、OpenCode、Grok 都会读取它。只想装一份让多个工具可用时，优先装这里。

### 安装

先克隆仓库：

```bash
git clone https://github.com/zzzhangjian/ai-design-skills.git
cd ai-design-skills
```

**方式一：安装到用户级目录（所有项目可用）**

```bash
# 每行任选其一执行；SKILLS 变量只是让命令短一点
SKILLS="skills/ui-ux-design skills/ui-ux-review skills/design-evolution skills/video-editing skills/music-audio"

cp -R $SKILLS ~/.claude/skills/            # Claude Code
cp -R $SKILLS ~/.factory/skills/           # Factory Droid
cp -R $SKILLS ~/.agents/skills/            # Codex、DeepSeek Harness、OpenCode、Grok（通用目录）
cp -R $SKILLS ~/.config/opencode/skills/   # OpenCode 原生目录
cp -R $SKILLS ~/.grok/skills/              # Grok
cp -R $SKILLS ~/.trae-cn/skills/           # Trae 国内版（国际版用 ~/.trae/skills/）
cp -R $SKILLS ~/.workbuddy/skills/         # WorkBuddy
```

WorkBuddy 也可以不走命令行：打开 **专家·技能·连接器 → 技能 → 添加技能 → 上传技能**，把技能目录打包成 zip 导入即可。

**方式二：符号链接安装（推荐，`git pull` 即完成更新）**

```bash
for tool in ~/.claude/skills ~/.agents/skills; do
  mkdir -p "$tool"
  ln -s "$(pwd)/skills/design-evolution" "$tool/design-evolution"
done
```

把需要的技能和目录替换即可。符号链接对所有上表工具都有效（Codex、WorkBuddy、DeepSeek Harness 均明确支持跟随符号链接）。

**方式三：安装到单个项目（随仓库共享给团队）**

```bash
# 先确保目标目录存在，再复制（Claude Code / Grok / Trae / WorkBuddy / Factory Droid 同理）
mkdir -p <你的项目>/.claude/skills && cp -R skills/ui-ux-design skills/ui-ux-review <你的项目>/.claude/skills/

# Codex / DeepSeek Harness / OpenCode 认 .agents（OpenCode 也认 .claude）
mkdir -p <你的项目>/.agents/skills && cp -R skills/design-evolution <你的项目>/.agents/skills/
```

**工具细节与注意事项**

- **Claude Code**：全局或项目目录二选一即可；新会话自动扫描
- **Codex**：0.176.0 起初始技能列表默认只显示名称，按名称匹配触发；也可用 `$design-evolution` 显式调用。若要恢复列表中的描述，在 `~/.codex/config.toml` 设 `omit_skill_descriptions = false`
- **OpenCode**：技能 ID 取自目录名（`design-evolution`），与 frontmatter 的 name 无关；`@design-evolution` 手动加载
- **Grok**：完全兼容 Claude Code，读取 `.claude/skills/` 与 `~/.agents/skills/` 无需任何配置
- **Trae**：项目技能只加载可信目录；使用 `.agents/skills/` 需在 **设置 > 技能与命令 > 导入设置** 打开「启用 .agents 技能目录」；`<项目>/.trae/skills/` 与 `.agents/skills/` 重名时前者优先
- **DeepSeek Harness**：目录按优先级扫描（项目 `.dsh` > 项目 `.agents` > `~/.dsh` > `~/.agents`），目录被监听、增删技能无需重启
- **WorkBuddy**：技能开关在技能面板管理；市场/上传安装的技能与手动复制到 `~/.workbuddy/skills/` 的技能等效

**design-evolution 的数据说明**

知识库数据在技能目录的 `data/` 里，跟随安装位置走：

- 复制安装：日常增量（fetch、learn、journal）写进工具目录里的那份副本
- 符号链接安装：增量落在克隆目录中。建议定期 `git commit` 把你积累的知识库提交保存；`data/baselines/`（抓取基线缓存）与 `__pycache__/` 已被 `.gitignore` 排除

### 验证安装

新开一个会话，直接描述设计需求（技能会根据描述自动触发），或询问"你有哪些与 UI/UX 相关的技能？"，确认 `ui-ux-design`、`ui-ux-review` 与 `design-evolution` 已被加载。也可直接说「更新设计知识库，出今日设计日报」验证 design-evolution，说「帮我把这段视频剪成爆点」验证 video-editing（需要本机已安装 ffmpeg），说「生成一段 30 秒轻快的 BGM」验证 music-audio（无需任何额外依赖）。

## 使用示例

**设计新界面**

> 帮我设计一个面向自由职业者的开票（invoicing）Web 应用，风格简洁专业，需要列表页、详情页和新建页。

**优化现有界面**

> 这是我们的结算页截图，用户反馈"不知道下一步该点哪里"，帮我评审并给出修改方案。

**面向开发者**

> 用 ui-ux-design 给这个 React 后台设计一套暗色主题的 design token，输出为 CSS 变量。

**面向非专业用户**

> 我想开一家花店，需要一个简单的网站首页，帮我设计一下，并告诉我怎么把它做出来。

**每日增量与设计前热身**

> 更新设计知识库，从各来源抓取今天的增量，出一份设计日报。
>
> 帮我设计一个 SaaS 定价页之前，先从知识库检索几个可借鉴的组件与动效手法。

**视频剪辑**

> 帮我把这段 2 小时的直播录像剪成 3 条 1 分钟以内的爆点短视频，发抖音用，日韩综艺风。

**音乐与配乐**

> 给这个 3 分钟的视频配一段轻快的 BGM，说话的时候自动压低，响度达标发抖音。

## 创建新技能

```bash
cp -R templates/skill skills/my-new-skill
```

编辑 `skills/my-new-skill/SKILL.md`，然后在根目录 `README.md` 的技能表和 `skills/README.md` 中登记。命名、目录结构和质量要求见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 贡献

欢迎提交 Issue 和 Pull Request：新增技能、补充参考资料、改进现有流程或修正错误。请先阅读 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 许可证

[MIT](./LICENSE) © 2026 zhangjian
