#!/usr/bin/env python3
"""BGM 生成：本地合成背景音乐 / 音乐片段，输出 WAV（可选 MP3）。

仅依赖 Python 标准库 + ffmpeg（--mp3 编码时才需要）。四种情绪预设，
调性、速度、时长、乐器层均可控，适合给视频配乐或生成独立的音乐片段：

    python3 bgm.py calm --duration 60 --out bgm-calm.wav
    python3 bgm.py epic --key Am --bpm 90 --duration 45 --mp3
    python3 bgm.py upbeat --duration 15 --seed 7 --out jingle.wav

质感边界：合成器音色（PAD / 琶音 / 鼓组），是"功能音乐"而非人工编曲；
作为视频垫乐、转场 stinger、loop 素材合格，不冒充成品配乐。
"""

import argparse
import math
import shutil
import subprocess
import sys
import wave
from array import array

SR = 44100
NOTE_OFFSETS = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4,
                "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
                "A#": 10, "Bb": 10, "B": 11}
MAJOR, MINOR = "maj", "min"

# 情绪预设：bpm / 是否小调 / 和弦进行（相对根音的半音数 + 三和弦性质）/ 乐器层
MOODS = {
    "calm":   {"bpm": 72,  "minor": False, "key": "C",
               "prog": [(0, MAJOR), (7, MAJOR), (9, MINOR), (5, MAJOR)],
               "layers": ["pad", "arp"], "drums": None},
    "upbeat": {"bpm": 120, "minor": False, "key": "C",
               "prog": [(0, MAJOR), (7, MAJOR), (9, MINOR), (5, MAJOR)],
               "layers": ["pad", "arp", "drums"], "drums": "upbeat"},
    "tense":  {"bpm": 100, "minor": True, "key": "Am",
               "prog": [(0, MINOR), (8, MAJOR), (3, MAJOR), (10, MAJOR)],
               "layers": ["pad", "drums"], "drums": "tense"},
    "epic":   {"bpm": 90,  "minor": True, "key": "Am",
               "prog": [(0, MINOR), (3, MAJOR), (8, MAJOR), (10, MAJOR)],
               "layers": ["pad", "arp", "drums"], "drums": "epic"},
}
VALID_LAYERS = ("pad", "arp", "drums")

# 简易伪随机（--seed 可复现）：琶音八度跳变与力度变化
_rng_state = 0


def rng() -> float:
    global _rng_state
    _rng_state = (_rng_state * 1103515245 + 12345) & 0x7FFFFFFF
    return _rng_state / 0x7FFFFFFF


def die(msg: str) -> None:
    print(f"Error: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def freq(midi: float) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12.0)


def parse_key(key: str) -> tuple[int, bool]:
    """'C'/'Am'/'F#m' -> (根音音级, 是否小调)。"""
    k = key.strip()
    minor = k.endswith("m") and not k.endswith("maj")
    name = k[:-1] if minor else k
    if name not in NOTE_OFFSETS:
        die(f"无法识别调性 {key!r}，示例：C / G / Am / F#m")
    return NOTE_OFFSETS[name], minor


# ---------------------------------------------------------------- 音色合成

def add_tone(buf: array, start: int, dur: int, f: float, gain: float,
             timbre: str) -> None:
    """把一个音符加进总缓冲：相位累加振荡器 + ADSR 包络。"""
    n = len(buf)
    if start >= n:
        return
    length = min(dur, n - start)
    two_pi = 2.0 * math.pi
    if timbre == "pad":            # 双振荡器轻微失谐，慢起音
        detune = f * 1.004
        attack = int(length * 0.3)
        for i in range(length):
            t = i / SR
            env = min(1.0, i / attack) if attack else 1.0
            env *= math.exp(-0.35 * t)
            phase1 = (f * t) % 1.0
            phase2 = (detune * t) % 1.0
            s = math.sin(two_pi * phase1) + 0.8 * math.sin(two_pi * phase2)
            buf[start + i] += gain * env * 0.5 * s
    elif timbre == "pluck":        # 泛音叠加 + 指数衰减
        for i in range(length):
            t = i / SR
            env = math.exp(-6.0 * t) * min(1.0, i / (0.002 * SR))
            s = (math.sin(two_pi * f * t) + 0.5 * math.sin(two_pi * 2 * f * t)
                 + 0.18 * math.sin(two_pi * 3 * f * t))
            buf[start + i] += gain * env * 0.45 * s
    elif timbre == "saw":          # 奇次谐波近似锯齿，硬气一些
        for i in range(length):
            t = i / SR
            env = min(1.0, i / (0.05 * SR)) * math.exp(-0.5 * t)
            s = (math.sin(two_pi * f * t) + 0.33 * math.sin(two_pi * 3 * f * t)
                 + 0.2 * math.sin(two_pi * 5 * f * t))
            buf[start + i] += gain * env * 0.4 * s
    elif timbre == "kick":         # 150Hz -> 45Hz 下扫 + 快衰减
        for i in range(length):
            t = i / SR
            sweep = 45.0 + (150.0 - 45.0) * math.exp(-t * 22)
            env = math.exp(-t * 14)
            phase = (sweep * t) % 1.0
            buf[start + i] += gain * env * math.sin(two_pi * phase)
    elif timbre == "hat":          # 白噪声差分近似高通 + 极快衰减
        prev = 0.0
        for i in range(length):
            t = i / SR
            noise = rng() * 2 - 1
            hp = noise - prev
            prev = noise
            buf[start + i] += gain * hp * math.exp(-t * 60) * 0.3
    elif timbre == "snare":        # 噪声 + 190Hz 骨干音
        for i in range(length):
            t = i / SR
            noise = (rng() * 2 - 1) * math.exp(-t * 24)
            tone = math.sin(two_pi * 190 * t) * math.exp(-t * 18)
            buf[start + i] += gain * (0.7 * noise + 0.3 * tone) * 0.5


def schedule(mood: dict, bars: int, root: int, minor: bool, seed: int,
             layers: list[str]) -> list[tuple]:
    """展开成事件列表 (采样点, 时长样本, 频率, 增益, 音色)。"""
    global _rng_state
    _rng_state = seed & 0x7FFFFFFF
    beat = 60.0 / mood["bpm"]
    bar = 4 * beat
    events: list[tuple] = []
    pad_timbre = "saw" if mood["drums"] == "epic" else "pad"

    for bar_i in range(bars):
        t0 = bar_i * bar
        degree, quality = mood["prog"][bar_i % len(mood["prog"])]
        base = root + degree
        third = base + (3 if quality == MINOR else 4)
        fifth = base + 7
        chord = [base, third, fifth]

        if "pad" in layers:                       # 整小节和声垫
            for note in chord + [base + 12]:
                events.append((int(t0 * SR), int(bar * SR * 1.05),
                               freq(note - 12), 0.30, pad_timbre))
        if "arp" in layers:                       # 八分音符琶音，种子控制跳变
            tones = chord + [chord[0] + 12]
            for step in range(8):
                if rng() < 0.18:                  # 少量休止制造呼吸
                    continue
                oct_up = 12 if rng() < 0.3 else 0
                note = tones[step % 4] + 12 + oct_up
                events.append((int((t0 + step * beat / 2) * SR),
                               int(beat * 0.45 * SR), freq(note),
                               0.22 + 0.08 * rng(), "pluck"))
        if "drums" in layers and mood["drums"]:
            g = {"upbeat": 0.9, "tense": 0.7, "epic": 1.0}[mood["drums"]]
            for b in range(4):
                bt = t0 + b * beat
                if mood["drums"] in ("upbeat", "epic") and b in (0, 2):
                    events.append((int(bt * SR), int(0.3 * SR), 0, g, "kick"))
                if mood["drums"] == "tense":
                    events.append((int(bt * SR), int(0.3 * SR), 0, g * 0.7, "kick"))
                if mood["drums"] in ("upbeat", "epic") and b in (1, 3):
                    events.append((int(bt * SR), int(0.25 * SR), 0, g * 0.8, "snare"))
                if mood["drums"] != "tense" or b % 2 == 1:
                    events.append((int((bt + beat / 2) * SR), int(0.08 * SR),
                                   0, g * 0.5, "hat"))
    return events


def render(events: list[tuple], total: int, fade_out: float) -> array:
    buf = array("d", bytes(8 * total))
    for start, dur, f, gain, timbre in events:
        add_tone(buf, start, dur, f, gain, timbre)
    fade_n = int(fade_out * SR)
    for i in range(fade_n):                       # 收尾淡出，避免生硬截断
        idx = total - fade_n + i
        buf[idx] *= 1.0 - i / fade_n
    peak = max(1e-9, max(abs(s) for s in buf))
    scale = 0.85 / peak                           # 峰值归一到 -1.4 dBFS
    return array("h", (max(-32767, min(32767, int(s * scale * 32767)))
                       for s in buf))


def encode_mp3(wav_path: str, mp3_path: str) -> None:
    if not shutil.which("ffmpeg"):
        die("未找到 ffmpeg，无法编码 MP3；先安装（macOS: brew install ffmpeg），"
            "或去掉 --mp3 只输出 WAV")
    p = run(["ffmpeg", "-v", "error", "-y", "-i", wav_path,
             "-c:a", "libmp3lame", "-q:a", "4", mp3_path])
    if p.returncode != 0:
        die(f"MP3 编码失败：{p.stderr.decode(errors='replace').strip()[:300]}")


def main() -> None:
    ap = argparse.ArgumentParser(description="本地合成 BGM / 音乐片段（WAV）")
    ap.add_argument("mood", choices=sorted(MOODS), help="情绪预设")
    ap.add_argument("--key", help="调性，如 C / G / Am / F#m（默认随情绪）")
    ap.add_argument("--bpm", type=int, help="速度（默认随情绪）")
    ap.add_argument("--duration", type=float, default=30, help="时长秒（默认 30）")
    ap.add_argument("--seed", type=int, default=42, help="随机种子（可复现）")
    ap.add_argument("--layers", help="乐器层，逗号分隔：pad,arp,drums")
    ap.add_argument("--out", help="输出 WAV 路径（默认 bgm-<mood>.wav）")
    ap.add_argument("--mp3", action="store_true", help="同时编码 MP3")
    args = ap.parse_args()

    if args.duration <= 0 or args.duration > 600:
        die("--duration 需在 0–600 秒之间")
    mood = MOODS[args.mood]
    bpm = args.bpm if args.bpm is not None else mood["bpm"]
    if not 30 <= bpm <= 200:
        die("--bpm 需在 30–200 之间")
    key = args.key or mood["key"]
    root_pc, key_minor = parse_key(key)
    if bool(key_minor) != mood["minor"]:
        print(f"注: {key} 是{'小' if key_minor else '大'}调，"
              f"而 {args.mood} 预设为{'小' if mood['minor'] else '大'}调进行，"
              f"将按 {key} 的调性展开进行", file=sys.stderr)
    minor = key_minor
    layers = [x.strip() for x in args.layers.split(",")] if args.layers \
        else list(mood["layers"])
    for layer in layers:
        if layer not in VALID_LAYERS:
            die(f"未知乐器层 {layer!r}，可选：{', '.join(VALID_LAYERS)}")

    beat = 60.0 / bpm
    bars = max(1, round(args.duration / (4 * beat)))
    total = int(bars * 4 * beat * SR) + int(1.5 * SR)   # 尾部留淡出空间
    root = 45 + root_pc                                  # A2 附近起，低音区
    events = schedule(mood, bars, root, minor, args.seed, layers)
    samples = render(events, total, fade_out=1.5)

    out = args.out or f"bgm-{args.mood}.wav"
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(samples.tobytes())
    print(f"✓ 已生成 {out}（{args.mood} · {bpm} bpm · {bars} 小节 · "
          f"{len(samples) / SR:.1f}s · seed={args.seed}）")
    if args.mp3:
        encode_mp3(out, out[:-4] + ".mp3")
        print(f"✓ 已编码 {out[:-4] + '.mp3'}")


if __name__ == "__main__":
    main()
