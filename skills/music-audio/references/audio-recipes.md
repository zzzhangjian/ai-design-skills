# 音频处理配方库（ffmpeg）

全部配方已在 ffmpeg 7.1.1 真机验证。占位符：`<dur>` 秒数、`<st>` 起始秒。
三个已踩过的坑，写配方时直接规避：

1. `atempo` 合法区间 **[0.5, 100]**：0.4x 这类值必须链式（`atempo=0.8,atempo=0.5`）
2. `amix` 默认把各路音量除以路数（响度减半）：混音一律加 `normalize=0`
3. `stream_loop -1`（无限循环）喂给 `amix duration=first` 会死锁：循环垫乐用**有限次数** + `atrim` 截断

## 响度与测量

| 用途 | 目标 | 命令 |
|---|---|---|
| 视频 / 短视频成片 | `-14 LUFS` | `loudnorm=I=-14:TP=-1.5:LRA=11` |
| 播客 | `-16 LUFS` | `loudnorm=I=-16:TP=-1.5:LRA=11` |
| 广播交付 | `-23 LUFS` | `loudnorm=I=-23:TP=-1:LRA=9` |

```bash
# 响度规范（单遍；交付级精度用两遍：先跑一遍取打印的 Measured 值再二次传入）
ffmpeg -i in.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11" out.wav
# 实测验证（本机验证：-15.5 LUFS 输入 → -13.9 LUFS 输出）
ffmpeg -nostats -i out.wav -af "ebur128=framelog=verbose" -f null - 2>&1 | grep -E 'I:|LRA:'
# 快速电平体检
ffmpeg -i in.wav -af volumedetect -f null - 2>&1 | grep -E 'mean_volume|max_volume'
```

## 人声处理

```bash
# 降噪（FFT 降噪，nr 降噪量 dB、nf 本底噪声目标）
ffmpeg -i noisy.wav -af "afftdn=nr=12:nf=-25" clean.wav

# 去头部静音（实测 3s→2s）
ffmpeg -i in.wav -af "silenceremove=start_periods=1:start_threshold=-45dB" out.wav

# 去直流偏移 + 切除人声无用的低频（男声 80Hz / 女声 100Hz 起）
ffmpeg -i in.wav -af "highpass=f=80" out.wav

# 淡入淡出
ffmpeg -i in.wav -af "afade=t=in:st=0:d=0.5,afade=t=out:st=<dur-1>:d=1" out.wav

# 精确增益
ffmpeg -i in.wav -af "volume=-6dB" out.wav
```

## 音高与速度

```bash
# 变速不变调（1.3x；越界值链式，见坑 1）
ffmpeg -i in.wav -af "atempo=1.3" out.wav

# 升半音、时长不变（asetrate 变采样率拉高音高，atempo 反向补偿时长）
# 本机实测时长 5.97s≈6s 保持不变
ffmpeg -i in.wav -af "asetrate=44100*1.0595,aresample=44100,atempo=0.9439" out.wav

# 降半音：asetrate=44100/1.0595,aresample=44100,atempo=1.0595
```

## 声像与人声提取

```bash
# 消人声（karaoke）：中置声道相消。实测：中置 440Hz 消失，仅侧边内容保留
ffmpeg -i song.wav -af "pan=stereo|c0=c0-c1|c1=c1-c0" karaoke.wav
# 注意：pan 里不能写负增益（-c0 会报错），减法用上面的相减形式

# 中置提取（近似保留主唱/对话；实测保留中置并残留一半侧边）
ffmpeg -i song.wav -af "pan=mono|c0=0.5*c0+0.5*c1" center.wav
```

## BGM 与人声混音（配乐核心）

```bash
# sidechain ducking：人声出现时自动压低 BGM
# 实测：人声段 BGM -16.3 dB，间隙段 -14.8 dB（阈值/比值按素材微调）
ffmpeg -i bgm.wav -i voice.wav -filter_complex \
  "[1:a]asplit=2[sc][mix];\
   [0:a][sc]sidechaincompress=threshold=0.05:ratio=6:attack=80:release=400[bed];\
   [bed][mix]amix=inputs=2:duration=first:normalize=0[out]" \
  -map "[out]" mix.wav

# 电平参考：垫乐 bed 混入前 -8dB 左右，最终成片 loudnorm 到 -14 LUFS

# ducking 效果验证：分人声开/关两段各测 mean_volume，ON 段应显著更低
ffmpeg -ss 0.2 -t 0.6 -i mix.wav -af volumedetect -f null - 2>&1 | grep mean_volume
```

## BGM 拼接与垫满视频

```bash
# 无缝循环（1s 三角窗交叉淡化；实测 8.17+8.17-1 = 15.33s）
ffmpeg -i bgm.wav -i bgm.wav -filter_complex \
  "[0:a][1:a]acrossfade=d=1:c1=tri:c2=tri[out]" -map "[out]" loop.wav

# BGM 垫满视频时长（有限循环 + atrim 截断；无限循环会死锁，见坑 3）
ffmpeg -stream_loop 50 -i bgm.wav -i video.mp4 -filter_complex \
  "[0:a]atrim=0:<dur>,afade=t=out:st=<dur-1>:d=1,volume=-8dB[bgm];\
   [bgm][1:a]amix=inputs=2:duration=first:normalize=0[aout]" \
  -map 1:v -map "[aout]" scored.mp4
```

## 抽取与格式

```bash
# 从视频抽音频（容器原生格式直存）
ffmpeg -i video.mp4 -vn -c:a copy audio.m4a

# WAV → MP3 / M4A，统一重采样
ffmpeg -i in.wav -ar 44100 -ac 2 -c:a libmp3lame -q:a 4 out.mp3
ffmpeg -i in.wav -ar 44100 -ac 2 -c:a aac -b:a 192k out.m4a
```

## 音乐生成服务优先级

本地合成（`bgm.py`）是零依赖默认能力，电子功能音乐质感。若用户环境配置了
音乐生成服务（Suno / Stable Audio 等 API 或本地模型），生成完整编曲时优先用之，
并在交付说明中注明来源与版权条款；本地合成用于垫乐、stinger、临时配乐。
