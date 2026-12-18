# AI Design Skills

> 面向前端设计师、软件开发人员与非专业人士的 UI/UX 设计与优化 AI 技能（Skills）仓库

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

A collection of agent skills for UI/UX design and optimization, built for frontend designers, developers, and non-designers.

## 这是什么

AI Design Skills 是一组遵循 `SKILL.md` 格式、可被 Claude Code、Factory Droid 等 AI 编码助手直接调用的技能包。每个技能是一个独立的目录，里面写清楚了"何时使用、按什么流程执行、输出什么"，以及可选的参考资料和脚本。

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
│   └── ui-ux-review/
│       └── SKILL.md
└── templates/
    └── skill/                 # 新技能模板
        └── SKILL.md
```

每个技能目录遵循统一约定：

```
skills/<skill-name>/
├── SKILL.md       # 必填：frontmatter（name、description）+ 执行说明
├── references/    # 可选：按需加载的参考资料（规范、模式库、案例）
├── scripts/       # 可选：可执行脚本（校验、生成、转换）
└── assets/        # 可选：模板、图片等静态资源
```

## 快速开始

### 前置要求

- 已安装支持 `SKILL.md` 技能的 AI 工具，如 Claude Code、Factory Droid
- Git

### 安装

先将仓库克隆到本地（把地址替换为实际仓库地址）：

```bash
git clone https://github.com/zzzhangjian/ai-design-skills.git
cd ai-design-skills
```

**方式一：安装到全局技能目录（所有项目可用）**

```bash
# Claude Code
cp -R skills/ui-ux-design skills/ui-ux-review ~/.claude/skills/

# Factory Droid
cp -R skills/ui-ux-design skills/ui-ux-review ~/.factory/skills/
```

> 想随时 `git pull` 获取更新？用符号链接代替复制，技能目录会跟随仓库更新：
>
> ```bash
> ln -s "$(pwd)/skills/ui-ux-design" ~/.claude/skills/ui-ux-design
> ln -s "$(pwd)/skills/ui-ux-review" ~/.claude/skills/ui-ux-review
> ```

**方式二：安装到单个项目（随仓库共享给团队）**

```bash
cp -R skills/ui-ux-design skills/ui-ux-review <你的项目>/.claude/skills/
```

**方式三：手动添加**

把需要的技能目录复制到你的工具对应的技能目录即可，无需构建步骤。其他支持 `SKILL.md` 格式的 Agent 工具同样适用。

### 验证安装

新开一个会话，直接描述设计需求（技能会根据描述自动触发），或询问"你有哪些与 UI/UX 相关的技能？"，确认 `ui-ux-design` 与 `ui-ux-review` 已被加载。

## 使用示例

**设计新界面**

> 帮我设计一个面向自由职业者的开票（invoicing）Web 应用，风格简洁专业，需要列表页、详情页和新建页。

**优化现有界面**

> 这是我们的结算页截图，用户反馈"不知道下一步该点哪里"，帮我评审并给出修改方案。

**面向开发者**

> 用 ui-ux-design 给这个 React 后台设计一套暗色主题的 design token，输出为 CSS 变量。

**面向非专业用户**

> 我想开一家花店，需要一个简单的网站首页，帮我设计一下，并告诉我怎么把它做出来。

## 创建新技能

```bash
cp -R templates/skill skills/my-new-skill
```

编辑 `skills/my-new-skill/SKILL.md`，然后在根目录 `README.md` 的技能表和 `skills/README.md` 中登记。命名、目录结构和质量要求见 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 贡献

欢迎提交 Issue 和 Pull Request：新增技能、补充参考资料、改进现有流程或修正错误。请先阅读 [CONTRIBUTING.md](./CONTRIBUTING.md)。

## 许可证

[MIT](./LICENSE) © 2026 zhangjian
