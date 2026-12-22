---
name: video-editing
slug: user-dacbf710-video-editing
displayName: Video Editing 视频剪辑
version: 1.0.0
summary: 长视频剪成短视频：响度与场景分析定位高能时刻，爆点、花絮、综艺感三种模式，内置日韩 / 港台 / 欧美风格手法库，含代理加速、稳定修复、一级校正与交付 QC，ffmpeg 直接出片
license: MIT
description: >-
  Cut long videos into short-form clips: highlight moments (爆点), bloopers and
  behind-the-scenes cuts (花絮), and variety-show style edits (综艺感) with burned-in
  captions, punch-in reframes, and sound effects. Use when the user asks to clip or
  cut a video, extract the best moments, make 花絮/爆点/综艺感 edits, edit in regional
  styles (日韩风 reaction cuts and freeze frames, 港台风 slow-mo and replays, 欧美风
  jump cuts and trailer structure), repurpose footage for 抖音/B站/YouTube Shorts, or
  add subtitles, zooms, or sound effects to a cut, or fix pacing and retention
  problems (dead-air removal, J/L-cuts, hook design, loop endings). Also handles
  proxy generation and conform, deshake and deflicker, a first-grade color pass
  with user LUTs, and pre-delivery QC with versioned handoff packages. Works from
  a local file or URL and produces finished clips with ffmpeg. Works for editors,
  developers, and non-professionals.
---

# Video Editing 视频剪辑

把一段长视频剪成可直接发布的短视频：找到高能时刻，按目标风格成片。

## 适用场景

- 直播录像、播客、访谈、课程、游戏录屏里挑高能片段（爆点）
- 从素材里挑 NG、口误、笑场、意外反应做花絮
- 给片段加花字、音效、急推急拉，做成综艺感二创
- 横屏长视频改竖屏短视频，适配抖音 / B站 / Shorts
- 简单剪切、拼接、转格式、压缩、抽音频、做 GIF

不适用：多轨时间线精剪、专业调色、AE 级特效合成（超出 ffmpeg 能力时如实说明，可给时间码清单交给人工软件）；用户没有素材文件时，不凭空生成实拍内容；用户无权使用的版权素材不处理。

## 输入

| 输入 | 处理方式 |
|---|---|
| 视频文件路径 | 直接处理；先 ffprobe 确认可读 |
| 视频URL | 有下载工具（yt-dlp / curl 直链）时下载到临时目录；下载不了请用户提供文件 |
| 字幕文件（.srt/.vtt） | 作为选段与花字依据，爆点定位优先级高于响度分析 |
| 风格参考片 / LUT（.cube） | 参考片用于风格推断；LUT 用 `lut3d` 套用，套前先做一级校正归一 |
| 只有主题没有素材 | 向用户索要素材；明确说明无法凭空生成实拍视频 |
| 模式 / 平台 / 条数未说 | 按工作流程第 1 步先问 |

## 后期工序定位

本技能覆盖后期工序链（数据与素材 → 剪辑 → 视效 → 调色 → 音频 → 交付）中 agent 可执行的部分。完整坐标表、修剪刀法对照、叙事语法拉片清单、节奏模型与协作版本规范见 `references/post-map.md`。要点：分析与选段在时间码一致的代理副本上做，成片回批（Conform）到原片；样片确认即画面锁定（Picture Lock），锁定后只做技术性修正；节奏、呼吸与情绪的终审权在人。

## 工作流程

1. **确认目标**：模式（爆点 / 花絮 / 综艺感 / 简单剪切）、目标平台、单条时长范围、要几条。信息不足先问，最多 3 个问题。产出：明确的需求清单
2. **检查工具链**：`ffmpeg -version` 与 `ffprobe -version`。缺失时给出安装指引（macOS `brew install ffmpeg`），装好后继续；用户不愿安装则退化为只输出时间码剪辑方案，并明确说明没有产出视频文件。产出：工具链确认
3. **体检与分析**：ffprobe 拿时长、分辨率、帧率（`r_frame_rate` 与 `avg_frame_rate` 不等即 VFR，先转 CFR）；下载素材先核对校验和；高分辨率 / 长片先生成代理加速；LOG 灰平素材向用户要转换 LUT；再跑 `scripts/analyze.py` 拿响度峰值、静音段、场景切换，以候选为锚点做拉片式通看。产出：素材体检摘要 + 候选时刻表
4. **选段**：按「模式标准」把候选落到时间码，每段写明入选理由与组接语法（动作匹配 / 视线匹配 / 空镜头遮挡，见 `references/post-map.md` 拉片清单）；有字幕时优先按内容语义选段，响度与场景作为佐证。产出：选段清单（表）。选段把握不大或用户要求时，先给清单等确认再执行
5. **执行剪辑**：按「ffmpeg 配方」先出 1 条样片（含必要的 deshake 稳定、去闪烁、一级校正与套 LUT），确认风格后批量出片。产出：成片文件
6. **质检与交付**：QC 检测（黑帧 / 定帧 / 响度 / 校验和，配方见 `references/advanced-recipes.md`），按「输出规范」打包版本化交接包。产出：成片文件 + 交接包

## 三种模式

### 爆点模式

判断标准（按优先级）：

1. 字幕 / 转写中的金句、结论、反转表述（内容证据最硬）
2. 响度峰值窗口（`analyze.py` 的 `loudness_top`）前后 3 秒内有语音
3. 可观察的反应信号：笑声、掌声、情绪突变

单条规格：15–60 秒；**前 3 秒必须落在冲突或结论上**（钩子），不把铺垫放在开头。结构公式：`钩子（0–3s）→ 压缩铺垫 → 高能原句完整保留 → 一句收束`。原句不截断、不改写。

### 花絮模式

判断标准：NG、口误、笑场、意外打断、真实反应；位置特征是静音段（停顿、憋笑）与响度突变的交界处，`analyze.py` 的 `silences` 边界即候选。

单条规格：5–20 秒；保留原声与真实感，不修音、不加美化滤镜；一条不超过 3 个事件，多了拆两条。BGM 不配或只垫 `-18dB` 以下低音量，环境声保留。

### 综艺感模式

在爆点或花絮基础上叠加强调结构，每项有明确触发点：

| 效果 | 规格 | 触发点 |
|---|---|---|
| 花字字幕 | 关键词放大 1.3 倍；主色白 `#FFFFFF` + 黑描边（Outline ≥2），强调色 `#FFD700` 或 `#FF3B30` 且必须带描边；每屏 ≤2 行，上下各留 15% 安全区 | 强调词、梗、数字 |
| 音效 | 转场 whoosh、强调"咚"、笑点后掌声；全片 ≤8 个 | 转场、金句落点、笑点 |
| 急推急拉 | 画面放大 1.0→1.15，持续 0.3–0.5 秒 | 强调词瞬间 |
| 变速 | 铺垫 1.2–1.5x，金句 1.0x，收尾可 0.9x | 段落级 |
| BGM ducking | 原声出现时 BGM 降到约 `-12dB`，间隙回到 `-8dB` | 全程 |

边界意识：综艺感是"强调结构"，不是特效堆料——加每个效果前先说出它强调了什么，说不出就不加。

## 风格手法库

风格决定"怎么表达"，与三种模式正交：**模式负责选段，风格负责镜头语言、字幕与音效的组织方式**。

| 风格 | 一句话识别特征 |
|---|---|
| 日韩 | 反应插切 + 花字拟声词密集 + 卡点变速 + 静帧定格与慢推 |
| 港台 | BGM 扛情绪 + 慢镜硬切交替 + 关键镜头回放 + 抽帧顿挫 |
| 欧美 | jump cut 直给 + B-roll 覆盖 + speed ramp + 预告片三幕与标题卡 |

用户点名风格时按对应手法执行；没点名时按素材与平台推断（游戏集锦、评测 → 欧美；vlog、偶像反应 → 日韩；剧情混剪、情怀向 → 港台），并在选段清单里说明推断结果与理由。各风格的完整手法清单与 ffmpeg 配方见 `references/style-playbook.md`：日韩的反应插切、静帧定格、慢推；港台的回放重播、抽帧、大字幕条；欧美的三幕标题卡、甩镜转场、speed ramp。手法库另含跨风格的**通用核心手法**（动作中切、J/L-cut、气口删除、跳剪平滑、room tone）、**完播结构手法**（钩子四型、情绪曲线、蒙太奇、loop 结尾）和**症状速查表**——成片哪里不对劲，先查速查表。一条成片主风格只选一种，点缀手法不超过 2 种。

## ffmpeg 配方

输出统一 `libx264 + aac`，各平台直接可用。`<start>` `<end>` 用秒或 `hh:mm:ss`。

```bash
# 探测：时长、分辨率、帧率、音轨（第一步必做）
ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=codec_type,codec_name,width,height,r_frame_rate \
  -of default=noprint_wrappers=1 input.mp4

# 候选时刻：响度峰值 / 静音段 / 场景切换
python3 scripts/analyze.py input.mp4 --top 10

# 粗剪（关键帧对齐，秒级精度，快速预览选段用）
ffmpeg -ss <start> -to <end> -i input.mp4 -c copy preview.mp4

# 精剪（帧级准确，成片用）
ffmpeg -ss <start> -i input.mp4 -t <dur> \
  -c:v libx264 -crf 18 -preset veryfast -c:a aac -b:a 192k clip.mp4

# 横转竖：中心裁切 9:16 再放大到 1080×1920
ffmpeg -i clip.mp4 -vf "crop=ih*9/16:ih:(iw-ih*9/16)/2:0,scale=1080:1920" vertical.mp4

# 烧录字幕（花字基础款；字体样式可加 FontSize/PrimaryColour）
ffmpeg -i clip.mp4 -vf "subtitles=captions.srt:force_style='FontSize=18,Outline=2'" out.mp4

# 综艺感急推急拉：目标区间单独放大 1.15 倍后与其他段落拼接
ffmpeg -ss <start> -i input.mp4 -t 0.4 \
  -vf "crop=iw/1.15:ih/1.15,scale=iw*1.15:ih*1.15" -c:v libx264 -crf 18 punch.mp4

# 响度标准化（平台主流 -14 LUFS）
ffmpeg -i clip.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11" -c:v copy out.mp4

# 变速（仅画面；音轨配合 atempo=1.3）
ffmpeg -i clip.mp4 -vf "setpts=PTS/1.3" -af "atempo=1.3" fast.mp4

# 无重编码拼接（各段编码参数一致时）
printf "file '01.mp4'\nfile '02.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy final.mp4

# 抽音频 / GIF 预览
ffmpeg -i clip.mp4 -vn -c:a libmp3lame -q:a 4 audio.mp3
ffmpeg -ss <start> -t 5 -i clip.mp4 -vf "fps=12,scale=480:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" preview.gif
```

音效素材不随技能分发（版权）：用用户提供的音效文件混入（`-i sfx.wav -filter_complex "[1]adelay=3000|3000[s];[0:a][s]amix=inputs=2:duration=first:normalize=0"`），或用 `anoisesrc` + 音量包络合成简单 whoosh。

## 平台参数

| 平台 | 画幅 | 单条时长 | 响度 | 要点 |
|---|---|---|---|---|
| 抖音 / TikTok | 1080×1920 竖 | 常规 ≤60s | `-14 LUFS` | 前 3 秒决定完播，钩子必放 |
| B站 | 1920×1080 横或 1080×1920 竖 | 1–3 min | `-14 LUFS` | 可保留较多铺垫 |
| YouTube Shorts | 1080×1920 竖 | ≤60s | `-14 LUFS` | 标题加 `#Shorts` |

## 输出规范

输出目录 `<素材名>_cuts/`：

```
<素材名>_cuts/
├── 01-爆点-开场即结论.mp4     # 序号-模式-一句话主题
├── 02-花絮-笑场连环.mp4
├── captions/01.srt            # 烧录前的字幕源文件一并保留
└── 剪辑报告.md
```

`剪辑报告.md` 必含：

1. 选段清单表：文件、源时间码、时长、入选理由、用了哪些效果
2. 未采用但接近的候选时刻及原因
3. 复剪建议：指出"想更短从哪切、想更冲击开头怎么换"，给出具体时间码
4. QC 记录：黑帧 / 定帧检测结果、响度实测值、成片校验和（SHA256）

版本化交接包：文件按 `项目_YYYYMMDD_版本_分辨率` 命名（如 `ai-design_20261222_v2_1080p.mp4`，禁用"最终版"），每次修改只升一号。需要回批到专业软件时附 `cuts.csv` 或 CMX3600 EDL（模板见 `references/advanced-recipes.md`）；涉及混音时按分轨交付（对白 / 音乐 / 音效各一条，配方同前）；音乐素材来源与 seed 写进报告（版权标注）。

三类人群的侧重（CONTRIBUTING 的「设计师」在本技能映射为剪辑师 / 内容创作者）：

- **剪辑师 / 设计师**：完整时间码表 + ffmpeg 参数（CRF、响度、帧率取舍说明），可直接进自己的时间线
- **开发者**：命令序列可脚本化，参数用变量表达，方便批处理多期素材
- **非专业用户**：成品文件位置 + 每条一句话说明 + 发布到目标平台的操作提示，不展开参数

## 质量清单

- [ ] 每个选段时间码来自 ffprobe / analyze.py 的真实输出，不是估计值
- [ ] 爆点条目前 3 秒有钩子；金句原句完整未截断
- [ ] 花絮保留了原声与真实感，没有过度修饰
- [ ] 综艺感的每个效果都能说出强调了什么，全片音效 ≤8 个
- [ ] 剪切点尽量落在动作或声音里（cut on action / J-cut），相邻镜头时长有对比，不是等长连排
- [ ] 指定了风格的成片符合手法库识别特征；未指定时已说明推断的风格及理由，一条片内主风格只有一种
- [ ] 成片用 ffprobe 复检（时长、流完整、非 0 字节），响度已标准化到 `-14 LUFS`
- [ ] 剪辑报告含选段理由、未采用候选和复剪建议
- [ ] 素材来源合法，未处理用户无权使用的版权内容
- [ ] 交付前 QC 通过：无计划外黑帧与定帧（blackdetect / freezedetect），校验和已记录
- [ ] 代理上做的选段已在原片回批执行，时间码逐帧一致

## 参考资料

- `scripts/analyze.py`：响度峰值窗口、静音段、场景切换点检测。仅依赖 Python 标准库 + ffmpeg/ffprobe；长视频开 `--no-scenes` 跳过逐帧场景分析以加速
- `references/post-map.md`：后期工序坐标表、修剪刀法对照、叙事语法拉片清单、节奏模型、协作与版本规范
- `references/advanced-recipes.md`：代理 / 回批、稳定修复、抠像贴片、一级校正与 LUT、交付 QC、EDL 与分轨配方（全部实测）
