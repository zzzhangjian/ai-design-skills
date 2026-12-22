# 风格手法库：日韩 / 港台 / 欧美

风格决定"怎么表达"，与三种模式（爆点 / 花絮 / 综艺感）正交：**模式负责选段，风格负责镜头语言、字幕与音效的组织方式**。先按模式选出段落，再按风格组织表达。

| 维度 | 日韩 | 港台 | 欧美 |
|---|---|---|---|
| 节奏 | 卡点密、碎切多、变速频繁 | 慢镜与硬切交替、BGM 驱动 | 硬切直给、speed ramp 无级变速 |
| 字幕 | 花字 + 拟声词铺满 | 大号字幕条、关键词重字 | 极简关键词、能不加就不加 |
| 音效 | 密集（每 3–5s 一个反应音） | 少而准，情绪交给配乐 | 鼓点卡点、音爆（braam） |
| 镜头 | 反应特写插切、静帧定格 | 多角度回放重播、抽帧顿挫 | jump cut、B-roll 覆盖 |

## 日韩风格

**识别特征**：反应插切、密集花字、拟声词、卡点变速；日式另加静帧定格、集中线、漫画拟声字、旁白解说。

### 手法清单

1. **反应插切**：说话人镜头 2–4 秒 → 插切听众表情特写 0.5–1 秒 → 切回。韩综的节奏引擎，用在笑点与爆点后
2. **静帧定格**：关键瞬间画面停住 0.5–1.5 秒，可加一帧白闪过渡
3. **集中线 / 拟声贴片**：定格帧上叠集中线 PNG 或拟声字（"咚！""ドン!"），0.5–1 秒后消失
4. **卡点变速**：音乐鼓点处 1.0x → 0.5x 慢放 → 1.0x 回来，慢放段 0.5–1 秒
5. **慢推镜头**：整段缓慢放大（1.0 → 1.1），日剧回忆、情绪铺垫常用

### ffmpeg 配方

```bash
# 静帧定格 1 秒（末帧冻结）
ffmpeg -i seg.mp4 -vf "tpad=stop_mode=clone:stop_duration=1" freeze.mp4

# 卡点慢放段（0.5x，画面与声音同步减速）
ffmpeg -ss <start> -i in.mp4 -t <dur> -vf "setpts=2*PTS" -af "atempo=0.5" slow.mp4

# 慢推（视频输入：每帧 zoom 累加，d=1）
ffmpeg -i seg.mp4 -vf "scale=8000:-1,zoompan=z='min(zoom+0.0004,1.1)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'" pushin.mp4

# 叠集中线 / 拟声 PNG（第 3–5 秒显示；素材需用户提供或另生成）
ffmpeg -i seg.mp4 -i line.png -filter_complex \
  "[0:v][1:v]overlay=(W-w)/2:(H-h)/2:enable='between(t,3,5)'" out.mp4
```

## 港台风格

**识别特征**：配乐扛情绪、慢镜与硬切交替、关键镜头回放重播、大号字幕条（繁体常见）、动作段抽帧顿挫。

### 手法清单

1. **慢镜硬切交替**：常速 2 秒 → 0.4x 慢镜 1 秒 → 硬切下一镜；慢镜落在动作顶点
2. **关键镜头回放**：事件瞬间播完 → 立刻重播同一段，加白色边框缩小画幅 + "REPLAY" 字样
3. **抽帧顿挫**：动作段落降到 12fps 再补回复原帧率，制造港式打斗的顿挫感
4. **大字幕条**：底部色块字幕条 + 大号粗体字，一屏一句
5. **BGM 驱动**：先选曲定情绪（燃 / 唏嘘 / 江湖），剪辑点全部落在乐句结拍上，音效只做画龙点睛

### ffmpeg 配方

```bash
# 抽帧顿挫（12fps 采样再补回 30fps，保时长）
ffmpeg -i seg.mp4 -vf "fps=12" -r 30 choppy.mp4

# 回放段：白色边框 + REPLAY 字样
ffmpeg -ss <start> -i in.mp4 -t 2 -vf \
  "drawbox=x=iw*0.04:y=ih*0.04:w=iw*0.92:h=ih*0.92:color=white:thickness=6,drawtext=text='REPLAY':fontcolor=white:fontsize=48:x=w-text_w-40:y=60" \
  replay.mp4

# 慢镜段（0.4x；atempo 下限 0.5，链式两级相乘到达 0.4）
ffmpeg -ss <start> -i in.mp4 -t <dur> -vf "setpts=2.5*PTS" -af "atempo=0.8,atempo=0.5" slow.mp4

# 与原段拼接（各段编码参数一致时可 -c copy，否则去掉改为重编码）
printf "file 'main.mp4'\nfile 'replay.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt out.mp4
```

## 欧美风格

**识别特征**：无片头硬切直给（jump cut）、B-roll 覆盖讲解、speed ramp、match cut；电影预告片风为三幕结构 + 黑场标题卡 + 音爆。

### 手法清单

1. **Jump cut**：同机位删除停顿与气口，一句话留信息核，观感语速提升 30% 以上
2. **B-roll 覆盖**：主声道连续不切，画面切空镜、演示素材、数据画面
3. **Speed ramp**：段内无级变速（ffmpeg 无原生 ramp，用 1.0 → 1.5 → 2.0 多段近似）
4. **预告片三幕**：铺垫 30% → 升级 40% → 高潮 30%，幕间黑场标题卡白字，配 braam 音爆
5. **鼓点卡点**：先抽 BGM 音频跑 `analyze.py` 找响度峰值，剪辑点对齐鼓点

### ffmpeg 配方

```bash
# 黑场标题卡 2 秒（白字居中）
ffmpeg -f lavfi -i "color=c=black:s=1920x1080:r=30:d=2" \
  -f lavfi -i "anullsrc=r=44100:cl=stereo" -shortest \
  -vf "drawtext=text='FINAL CUT':fontcolor=white:fontsize=64:x=(w-text_w)/2:y=(h-text_h)/2" \
  -c:v libx264 -crf 18 -c:a aac title.mp4

# 甩镜转场近似（xfade 快速滑动 0.2s；两段需同尺寸同帧率）
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
  "xfade=transition=slideleft:duration=0.2:offset=2.8" whip.mp4

# speed ramp 多段近似（1.0 → 1.5 → 2.0，每段单独出片后拼接）
ffmpeg -ss <s1> -i in.mp4 -t <d1> seg1.mp4
ffmpeg -ss <s2> -i in.mp4 -t <d2> -vf "setpts=PTS/1.5" -af "atempo=1.5" seg2.mp4
ffmpeg -ss <s3> -i in.mp4 -t <d3> -vf "setpts=PTS/2.0" -af "atempo=2.0" seg3.mp4
```

## 通用核心手法（跨风格基本功）

三种风格之下的底层手法。成片出问题，病根多半在这里，而不是风格没对。

1. **动作中切（cut on action）**：剪切点落在动作进行中——转身转到一半、手抬到一半就切，而不是动作结束后再切。静止画面之间的切换必然产生跳感，这是消除"剪辑感"的第一原则
2. **J-cut / L-cut**：J-cut 是下一镜的**声音先进入**（先听到钟声，再切到钟）；L-cut 是**画面切走、声音延续**（说话声压到对方的反应镜头上）。访谈与对话的自然感全靠这两招
3. **匹配剪辑（match cut）**：两镜在动作、形状或运动方向上匹配——关门切另一扇门、向右走出画接向右走入画，跨场景转移而不打断观看流
4. **气口删除（dead-air removal）**：删掉停顿、语气词与呼吸空拍，句首句尾只留 0.15s 余量。用 `analyze.py` 的 `silences` 定位，是 jump cut 的前期工序
5. **跳剪平滑（punch-in 平滑）**：同机位跳剪时让剪切点两侧画幅微缩放交替（1.00 → 1.06），跳变被解读为"有意强调"而不是事故
6. **镜头时长节奏**：快节奏 0.8–1.5s / 镜、叙事 2–4s / 镜、情绪段 4s+。相邻镜头时长要有对比（3s → 0.6s），等长镜头连排必闷
7. **环境声垫底（room tone）**：每段素材留 1s 底噪，拼接后铺回，避免"一剪就哑"

```bash
# L-cut：画面切到 B 后，A 的声音延续 0.4s 再让位（对话段最常用）
# amix 从 t=0 混合两路输入，B 的声音必须延迟 (A_dur+0.4)*1000 毫秒才能与 B 的画面对齐
# adelay 的毫秒值按声道写（立体声 a|b，单声道一个值）；末尾 -shortest 对齐视频时长
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
  "[0:v][1:v]concat=n=2:v=1:a=0[v];\
   [0:a]apad=pad_dur=0.4,atrim=0:<A_dur+0.4>[aa];\
   [1:a]adelay=<A_dur+0.4 秒的毫秒值>[ba];\
   [aa][ba]amix=inputs=2:duration=longest:normalize=0[aud]" \
  -map "[v]" -map "[aud]" -shortest out.mp4

# J-cut：B 的声音提前 0.4s 进入（adelay=(A_dur-0.4)*1000），B 尾部补 0.4s 对齐总时长
ffmpeg -i a.mp4 -i b.mp4 -filter_complex \
  "[0:v][1:v]concat=n=2:v=1:a=0[v];\
   [0:a]atrim=0:<A_dur>[aa];\
   [1:a]adelay=<A_dur-0.4 秒的毫秒值>,apad=pad_dur=0.4[ba];\
   [aa][ba]amix=inputs=2:duration=longest:normalize=0[aud]" \
  -map "[v]" -map "[aud]" -shortest out.mp4

# 跳剪平滑：切点一侧换 1.06 倍微放大画幅
ffmpeg -i seg.mp4 -vf "crop=iw/1.06:ih/1.06:(iw-iw/1.06)/2:(ih-ih/1.06)/2" zoomed.mp4

# 环境声提取：从素材安静处抽 1s 底噪，拼接后垫回
ffmpeg -ss <quiet_start> -t 1 -i in.mp4 -vn -c:a pcm_s16le roomtone.wav

# 气口删除：按 analyze.py 的 silences 输出（各留 0.15s）逐段剪出再拼接
ffmpeg -ss <s> -to <e> -i in.mp4 -c copy partN.mp4   # 预览；成片改重编码保帧级精度
```

## 结构手法（完播与节奏）

内容之外，决定完播率的是结构。

1. **开场钩子四型**（前 3 秒必占其一）：
   - **结果前置**：先给成品或结论，再讲过程——"这是剪完的效果，下面 3 步教你"
   - **悬念提问**：抛出观众真正在意的问题
   - **冲突直入**：从事故、争执、意外瞬间开场
   - **视觉奇观**：第一帧就是非常规画面
2. **情绪曲线**：张力 → 释放循环，每 15–20s 一个新信息点或转折；单条最高能放在 40–70% 处，开头放最大招之后一路下坡是完播大忌
3. **蒙太奇压缩**：过程性内容（赶路、备料、反复尝试）压成 4–8 个 1–2s 短镜配乐卡点，叙事时间压缩比 10:1 起步
4. **双重强调（double tap）**：同一短促片段连放两次（第二次可微放大），用于魔性瞬间，全片 ≤2 处
5. **画中画（PiP）**：反应视频标准版式——主画面 + 角落人脸摄像头窗
6. **竖屏双层排版**：横片转竖屏、中心裁切会裁掉人时，改用上画面下字幕带的双层版式
7. **Loop 结尾**：结尾画面或声音接回开头——最后半句钩回第一个词、动作闭环；观众不易察觉已循环，完播率直接受益
8. **收尾三选一**：半句留白切黑、下一条预告、循环闭合。不要"谢谢观看"

```bash
# 双重强调：同一片段连放两次
printf "file 'punch.mp4'\nfile 'punch.mp4'\n" > list.txt
ffmpeg -f concat -safe 0 -i list.txt -c copy echo.mp4

# 画中画：主画面 + 右下角人脸窗（占宽 28%）
ffmpeg -i main.mp4 -i cam.mp4 -filter_complex \
  "[1:v]scale=iw*0.28:-1[cam];[0:v][cam]overlay=W-w-24:H-h-24" pip.mp4

# 竖屏双层：黑底 1080x1920，横画面整体居中偏上，下方留字幕带
ffmpeg -i landscape.mp4 -f lavfi -i "color=c=black:s=1080x1920:r=30:d=<dur>" \
  -filter_complex "[1:v][0:v]overlay=(W-w)/2:220:shortest=1[vout]" \
  -map "[vout]" -map "0:a?" vertical.mp4
```

## 症状速查表

成片哪里不对劲，对号入座；处方通常要组合使用。

| 症状 | 处方 |
|---|---|
| 观感拖沓、语速慢 | 气口删除 + jump cut + punch-in 平滑 |
| 切换生硬、跳感强 | 动作中切 + J/L-cut + 匹配剪辑 |
| 完播率低、前 3 秒流失 | 钩子四型前置 + loop 结尾 + 首帧奇观 |
| 一剪就哑、声音断裂 | room tone 垫底 + L-cut 声音延续 |
| 平铺直叙没起伏 | 情绪曲线重排 + 蒙太奇压缩 + BGM 驱动 |
| 重点不突出 | double tap + punch-in + 花字（综艺感模式） |
| 横转竖人被裁掉 | 竖屏双层排版替代中心裁切 |

## 选用原则

- 用户点名风格 → 直接按对应手法库执行，成片能对上识别特征
- 用户没点名 → 按素材与平台推断：游戏集锦、科技评测 → 欧美；日常 vlog、偶像反应 → 日韩；剧情混剪、情怀向 → 港台。推断结果写进选段清单并说明理由
- 风格可混用，但一条成片内主风格只选一种，点缀手法（如定格、回放）不超过 2 种，避免风格打架
- **通用核心手法优先于风格手法**：先把基本功做对（动作中切、声音衔接、节奏对比），再叠风格；成片哪里不对劲，先查「症状速查表」
- 本库聚焦剪辑结构、节奏与字幕音效；专业调色（青橙、低饱和 LUT）不在 ffmpeg 落地范围内，需要时只输出调色方向建议
