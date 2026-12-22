---
name: music-audio
slug: user-dacbf710-music-audio
displayName: Music Audio 音乐音频
version: 1.0.0
summary: 本地合成 BGM 与音乐片段（四种情绪、调性速度可控），场景对齐配乐 + 人声 ducking，降噪 / 响度 / 音高等音频处理
license: MIT
description: >-
  Generate and edit music and audio locally. Synthesize background music in four
  mood presets (calm / upbeat / tense / epic) with controllable key, tempo,
  duration, and instrument layers; create standalone music segments (stingers,
  jingles, loops); score a video with scene-cut-aligned BGM and sidechain ducking
  under dialogue; process audio files (denoise, loudness normalization to -14
  LUFS, trim and fade, pitch shift, tempo change, center-channel karaoke
  extraction, format conversion). Use when the user asks to 生成 BGM, make
  background music, 配乐 or soundtrack a video, create a jingle or stinger, or
  process/edit audio (denoise, normalize loudness, remove vocals, change pitch,
  convert formats). Synthesis is functional electronic music via stdlib Python
  plus ffmpeg, not a full arrangement. Works for creators, developers, and
  non-professionals.
---

# Music Audio 音乐音频

生成音乐、给内容配乐、处理音频：零依赖本地能力，产物响度达标、参数可复现。

## 适用场景

- 视频需要 BGM：指定或推断情绪，本地合成垫乐并循环垫满时长
- 生成独立音乐片段：转场 stinger、栏目 jingle、短视频 loop（2–15 秒）
- 给视频配乐：BGM 对齐场景切换点，人声处自动 ducking，响度规范到 `-14 LUFS`
- 音频处理：降噪、去静音、变调不变速、消人声 / 中置提取、裁剪拼接、格式转换
- 内容生产线：与 `video-editing` 衔接——剪辑出的成片直接进入配乐环节

不适用：人工级编曲、人声演唱合成、扒带与翻唱（本地合成是 PAD / 琶音 / 鼓组的电子功能音乐质感，交付时如实说明）；重混、二创用户无权使用的版权音乐（配乐可用本地合成或用户持有版权的素材替代）。

## 输入

| 输入 | 处理方式 |
|---|---|
| 视频文件 | 配乐时用 ffprobe 拿时长；对齐点优先用 `video-editing` 技能的 `analyze.py` 场景切换检测（兄弟目录 `../video-editing/scripts/analyze.py`），未安装时请用户给关键时间点 |
| 情绪 / 用途描述 | 映射到四情绪预设；描述不够时按「工作流程」第 1 步问 |
| 音频文件 | 直接处理；先 `ebur128` / `volumedetect` 测量再动手 |
| 用户自己的音乐文件 | 优先使用（本地合成是兜底）；只做处理不做重混 |
| 外部音乐生成服务 | 用户环境已配置（Suno / Stable Audio 等 API）时优先用之并注明来源；默认走本地合成 |

## 工作流程

1. **确认目标**：用途（BGM / 片段 / 配乐 / 纯处理）、情绪、时长、交付格式。信息不足先问，最多 3 个问题。产出：明确的需求清单
2. **检查工具链**：`ffmpeg -version`；`bgm.py` 仅需 Python 标准库，无需额外依赖。产出：工具链确认
3. **分析素材**：配乐时测视频时长与场景切换点；音频处理时先测响度（`ebur128`）与峰值。产出：素材分析摘要
4. **生成或选定素材**：`bgm.py` 参数化生成（记录 mood / key / bpm / seed），或用户提供 / 外部服务产出。产出：候选音频文件
5. **处理与混合**：裁剪对齐、fade、ducking、loudnorm；混合后分段验证 ducking 生效。产出：成片音频
6. **交付**：按「输出规范」给文件、参数记录、复用建议

## 能力模式

### BGM 生成（`scripts/bgm.py`）

| 情绪 | 速度 | 进行 | 质感 |
|---|---|---|---|
| calm | 72 bpm | I–V–vi–IV（大调） | 慢起音 PAD + 柔和琶音，无鼓 |
| upbeat | 120 bpm | I–V–vi–IV（大调） | PAD + 琶音 + 鼓组，明快 |
| tense | 100 bpm | i–VI–III–VII（小调） | 低音区持续垫 + 脉冲底鼓 |
| epic | 90 bpm | i–III–VI–VII（小调） | 锯齿 PAD + 琶音 + 大鼓组 |

```bash
python3 scripts/bgm.py calm --duration 60 --out bgm-calm.wav
python3 scripts/bgm.py epic --key Am --bpm 90 --duration 45 --mp3
python3 scripts/bgm.py upbeat --duration 15 --seed 7 --out jingle.wav   # 同 seed 可复现
```

可控参数：`--key`（C / G / Am / F#m 等）、`--bpm`（30–200）、`--duration`（0–600s）、
`--layers`（pad,arp,drums 任意组合）、`--seed`（复现与变体）、`--mp3`。

### 音乐片段

- **Stinger / jingle**：2–5 秒单情绪短句，用 `--duration 3 --layers pad,arp`
- **Loop 素材**：整小节长度的循环体，用 `acrossfade` 做无缝衔接（配方库「BGM 拼接」节）
- **情绪对比组**：同一 seed 不同 mood，出风格一致的一组候选

### 配乐（scoring）

1. 测视频时长与场景切换点（对齐点也可由用户指定时间码）
2. BGM 循环垫满时长（有限循环 + `atrim`，见配方库坑 3）
3. 有对白 / 解说时上 sidechain ducking（人声段自动压低垫乐）
4. 关键切换点让鼓点 / 乐句落点对齐（必要时用 `--seed` 多试几版）
5. 成片 `loudnorm` 到 `-14 LUFS` 并复测

### 音频处理

核心配方（全部经 ffmpeg 7.1.1 实测）：响度规范与测量、`afftdn` 降噪、去头部静音、
变调不变速（`asetrate` + `atempo` 补偿）、消人声 / 中置提取、淡入淡出、格式转换。
完整配方与已验证参数见 `references/audio-recipes.md`，含三个已知坑（atempo 区间、
amix 归一化、无限循环死锁）的规避写法。

## 输出规范

输出目录 `<项目>_audio/`：

```
<项目>_audio/
├── bgm-calm-v2.wav            # 情绪-版本
├── jingle-15s.mp3
├── scored-final.mp4           # 配乐成片
└── 音频报告.md
```

`音频报告.md` 必含：

1. 生成参数表：每个文件的 mood / key / bpm / duration / seed（同 seed 可复现）
2. 响度记录：处理前 / 后的 `ebur128` 读数（目标 `-14 LUFS` ±1）
3. 配乐对齐点：用了哪些场景切换时间码，ducking 分段电平验证结果
4. 复用建议：想换情绪改哪个参数、想更 calm / 更 epic 怎么调

三类人群的侧重：

- **设计师**（设计与剪辑内容时）：给情绪参考、段落结构与画面对齐点表，参数表供与其他环节沟通
- **开发者**：`bgm.py` 与 ffmpeg 命令可直接进脚本 / CI，参数用变量表达便于批处理
- **非专业用户**：成品文件位置 + 每段一句话说明 + 发布平台的响度提示，不展开参数

## 质量清单

- [ ] 每个生成文件的 mood / key / bpm / duration / seed 已记录，同 seed 可复现
- [ ] 产物 ffprobe 复检（时长、非 0 字节）；响度 ebur128 复测在目标 ±1 LU 内
- [ ] 配乐 ducking 分段验证：人声段 BGM 电平低于间隙段
- [ ] 对齐点来自真实场景切换或用户指定时间码，不是估计值
- [ ] 边界如实：本地合成为电子功能音乐质感，未冒充人工编曲；外部服务产出已注明来源
- [ ] 未处理用户无权使用的版权素材

## 参考资料

- `scripts/bgm.py`：本地合成引擎（PAD / 琶音 / 鼓组，四情绪预设，仅标准库 + 可选 ffmpeg 编码）
- `references/audio-recipes.md`：完整 ffmpeg 音频配方库，全部实测，含已验证参数与三个坑的规避写法
