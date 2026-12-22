# 后期工程配方：素材管理 / 稳定修复 / 一级校正 / QC

全部配方已在 ffmpeg 7.1.1 真机验证。适用场景：素材管理、画面修复、
基础一级校正、交付质检——对应后期工序链「数据与素材 → 修复 → 调色（一级）→ 交付」
中 agent 可执行的部分。二级调色、CGI 合成、DCP 交付不在 ffmpeg 能力范围。

## 素材体检与代理

```bash
# 代理文件：高分辨率 / 长片先出低码率副本，分析与选段在代理上做，
# 时间码与原片一致，成片时用原始素材重跑配方（即"回批 / Conform"）
# 实测：1080p 5.8MB → 960 宽 250KB
ffmpeg -i input.mp4 -vf scale=960:-2 -c:v libx264 -preset veryfast -crf 23 \
  -c:a aac -b:a 128k proxy.mp4

# 帧率一致性体检：两值相等为恒定帧率（CFR）；不等为可变帧率（VFR）
# VFR 素材会导致 seek 不准与拼接错位，先转 CFR
ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,avg_frame_rate \
  -of csv=p=0 input.mp4        # 30/1,30/1 = CFR
ffmpeg -i vfr_input.mp4 -vsync cfr -r 30 -c:v libx264 -crf 18 cfr_fixed.mp4

# 素材下载/交付完整性：拷贝前后校验和一致才继续（Checksum）
shasum -a 256 input.mp4        # 记录哈希；拷贝后重算比对

# LOG / 灰平素材判断：波形图整体压在中间、缺乏纯黑纯白即疑似 LOG
ffmpeg -i input.mp4 -vf "waveform=mode=column:display=overlay" -frames:v 1 scope.png
```

LOG 素材（灰平画面）先问用户要转换 LUT（`.cube`），有则用 `lut3d` 还原
（见「一级校正」节）；拿不到再用 eq 拉对比度过渡，交付时注明未做正式还原。

## 画面稳定与修复

```bash
# 稳定：deshake 单遍（核心滤镜，无中间文件，实测可用）
ffmpeg -i shaky.mp4 -vf "deshake=rx=16:ry=16,unsharp=5:5:0.6" stable.mp4

# 时间性闪烁修复（延时摄影 / 老素材），size 为参与平滑的帧数
ffmpeg -i flicker.mp4 -vf deflicker=size=5 fixed.mp4
```

> 注意：两遍式 `vidstabdetect` + `vidstabtransform` 在 ffmpeg 7.1.1 的
> libvidstab 上有已知序列化兼容问题（`Cannot parse localmotion`，.trf 二进制
> 格式无法被同版本回读，已实测复现）。更新版 libvidstab 可用时优先 vidstab，
> 否则用上面的 deshake 单遍方案。

## 抠像与贴片叠加

```bash
# 绿幕贴片（花字底、表情包、台标）：chromakey 抠绿后 overlay 到主画面
# similarity(0.12) 控制抠色容差，blend(0.08) 控制边缘柔化
ffmpeg -i main.mp4 -i greenbox.mp4 -filter_complex \
  "[1:v]chromakey=0x00FF00:0.12:0.08[ck];\
   [0:v][ck]overlay=x=(W-w)/2:y=20:shortest=1[vout]" \
  -map "[vout]" out.mp4
```

## 基础一级校正（一级调色的 ffmpeg 子集）

范围：全局曝光 / 对比度 / 白平衡 / 饱和度。二级调色（局部选区、肤色隔离）
不做，如实告知用户交给 DaVinci Resolve / Baselight。

```bash
# 套用用户提供的 LUT（.cube），LOG 还原或风格统一
ffmpeg -i in.mp4 -vf "lut3d=file=look.cube" out.mp4

# 全局白平衡 + 曝光起点值（先测后调，勿一步到位）
ffmpeg -i in.mp4 -vf "colorbalance=rs=.05:bs=-.05,eq=brightness=0.03:contrast=1.05:saturation=1.1" out.mp4

# 调整前后的测量依据：波形图（亮度分布）与矢量图（色相分布）
ffmpeg -i in.mp4 -vf "waveform=mode=column:display=overlay" -frames:v 1 waveform.png
ffmpeg -i in.mp4 -vf "vectorscope=m=color3" -frames:v 1 vectorscope.png
```

校准原则：波形底部不裁黑（>0）、顶部不裁白（<255），中间调居中；
弱色偏每次 `colorbalance` 步进 ≤0.05，边调边看波形。

## 主观听觉（听觉视角 Point of Audition）

```bash
# "听到角色所听到的"：闪回 / 溺水 / 隔门听音——低通 + 房间回声
ffmpeg -i in.wav -af "lowpass=500,aecho=0.8:0.9:40|60:0.3|0.2" muffled.wav
```

## 交付 QC（质量检查）

```bash
# 黑帧检测（实测：2s 黑场段被完整检出）
ffmpeg -nostats -i final.mp4 -vf "blackdetect=d=1:pix_th=0.10" -an -f null - 2>&1 | grep blackdetect
# 定帧检测（片尾滞留帧 / 编码事故；黑场本身也是"冻结"，与 blackdetect 交叉确认）
ffmpeg -nostats -i final.mp4 -vf "freezedetect=n=-60dB:d=2" -an -f null - 2>&1 | grep freezedetect

# 响度复核（目标 -14 LUFS，测量方法见 music-audio 技能 audio-recipes.md）
# 封装完整性 + 时长核对 + 流完整：ffprobe 对照预期
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height \
  -of default=noprint_wrappers=1 final.mp4

# 交付校验和（交接包内附 SHA256，接收方比对）
shasum -a 256 final.mp4 > final.mp4.sha256
```

QC 通过标准：无计划外黑帧 / 定帧；响度达标 ±1 LU；时长与锁定版本一致；
流完整（音视频轨齐全）；校验和记录在交付说明中。

## 可导入剪辑清单（交接给专业软件）

选段清单除 Markdown 报告外，附机器可读版，供回批到 Premiere / Resolve：

```csv
# cuts.csv —— 列：序号,源文件,入点,出点,时长,模式,理由
1,interview.mp4,00:12:30,00:12:52,22s,爆点,"结论金句，响度峰值 00:12:41"
2,broll.mp4,00:03:05,00:03:08,3s,空镜头,"遮跳剪 + 交代场景"
```

CMX3600 EDL（Resolve / Premiere 可直接导入；时间码 HH:MM:SS:FF，帧率与项目一致）：

```
TITLE: CUTS v2
FCM: NON-DROP FRAME

001  AX       V     C        00:12:30:00 00:12:52:00 00:00:00:00 00:00:22:00
* FROM CLIP NAME: interview.mp4
002  AX       V     C        00:03:05:00 00:03:08:00 00:00:22:00 00:00:25:00
* FROM CLIP NAME: broll.mp4
```

## 分轨交付（Stems）

混音同时输出分轨，供后续修改与国际发行（对白 / 音乐 / 音效各一条）：

```bash
# 关键：asplit 复制后再 map——一个标签被 amix 消费后不能再作为输出
ffmpeg -i voice.wav -i bgm.wav -filter_complex \
  "[1:a]asplit=2[bmix][bstem];[bmix]volume=-8dB[bed];\
   [bed][0:a]amix=inputs=2:duration=first:normalize=0[mix]" \
  -map "[mix]" mix.wav -map "[bstem]" stem_music.wav
```
