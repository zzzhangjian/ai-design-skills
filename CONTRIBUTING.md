# 贡献指南

感谢你对 AI Design Skills 的关注。无论是新增技能、补充参考资料还是修正错误，都欢迎提交。

## 如何参与

- **报告问题**：技能没有触发、输出不符合预期、内容有误，请提交 Issue 并附上你的提问与技能的输出
- **新增技能**：按下方规范创建技能目录并提交 Pull Request
- **改进现有技能**：直接修改 `SKILL.md` 或 `references/`，在 PR 中说明改动动机

## 技能规范

### 命名

- 目录名与 frontmatter 中的 `name` 一致，使用小写字母和连字符（kebab-case），如 `design-system`
- 唯一例外：集合级总览 `skills/SKILL.md` 的 `name` 为 `ai-design-skills`（整库品牌标识），`description` 用中文（面向中文提问的用户）
- 名称描述能力而不是实现，避免过宽（`design`）或过窄（`red-button-hover`）

### SKILL.md 结构

```yaml
---
name: skill-name            # 必填，与目录名一致
slug: handle-skill-name     # SkillHub 发布：全网唯一、纯 kebab-case，建议 handle 前缀
displayName: Skill 显示名    # SkillHub 发布：对外展示名称
version: 1.0.0              # SkillHub 发布：严格 SemVer（x.y.z）
summary: 一句话简介          # SkillHub 发布：发布页展示用
license: MIT                # SkillHub 发布：开源许可证
description: >-              # 必填，英文，说明做什么 + 何时使用 + 面向谁
  ...
---
```

`name` 与 `description` 是技能加载器读取的必填项；`slug` / `displayName` / `version` / `summary` / `license` 五项是发布到 SkillHub 的必填项——`slug` 全网唯一且纯 kebab-case（不能含下划线），发布前用 `skillhub publish <目录> --dry-run` 本地预检。

正文使用统一的章节结构，便于阅读和维护：

| 章节 | 内容 |
|---|---|
| 适用场景 | 触发场景与不适用场景，帮助 agent 正确判断是否使用 |
| 输入 | 接受的输入类型，以及信息缺失时的处理方式 |
| 工作流程 | 有序步骤，每步说明做什么、产出什么、何时让用户确认 |
| 输出规范 | 输出结构、格式、必须包含的内容 |
| 质量清单 | 输出前的自检项，每一项都可以验证 |

### 目录约定

```
skills/<name>/
├── SKILL.md       # 必填，建议控制在 300 行以内
├── references/    # 可选，按需加载的长内容
├── scripts/       # 可选，可执行脚本
├── data/          # 可选，技能自带或运行产生的数据（知识库、状态文件）
└── assets/        # 可选，静态资源
```

保持 `SKILL.md` 聚焦于流程与判断。规范全文、模式库、案例等长内容放进 `references/`，并在正文中说明何时查阅。数据型技能（如 `design-evolution`）把种子数据与运行增量放在 `data/`，可再生的缓存与基线通过根目录 `.gitignore` 排除。

### 质量要求

- `description` 必须清楚描述触发场景，这是 agent 决定是否加载技能的主要依据
- 工作流程中的每一步都有明确产出
- 输出规范要求具体数值和可执行建议，避免空泛描述
- 至少包含一个质量清单，且每一项都可以验证
- 对设计师、开发者、非专业用户三类人群都给出了输出调整方式

## 提交 Pull Request

1. Fork 并克隆仓库
2. 从 `main` 创建分支：`feat/<skill-name>` 或 `fix/<描述>`
3. 新增技能：执行 `cp -R templates/skill skills/<name>`，填写后删除未使用的目录
4. 在根目录 `README.md` 的技能表和 `skills/README.md` 中登记
5. 本地验证：把技能复制到 `~/.claude/skills/`（或 `~/.factory/skills/`），用 2～3 个真实提问测试触发与输出
6. 提交 PR，说明新增或修改的内容、验证方式，并附上输出示例

## 许可

提交贡献即表示你同意贡献内容以 [MIT 许可证](./LICENSE) 发布。
