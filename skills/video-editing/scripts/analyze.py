#!/usr/bin/env python3
"""视频素材分析：响度峰值窗口、静音段、场景切换点。

仅依赖 Python 标准库 + ffmpeg/ffprobe，用于剪辑前的选段依据：

- loudness_top：按 RMS 响度排序的候选窗口（爆点模式的物理信号）
- silences：静音区间（花絮模式里停顿、憋笑、NG 的位置特征）
- scenes：场景切换时间点（粗剪分段参考）

用法：
    python3 analyze.py input.mp4                    # 全部分析，人读格式
    python3 analyze.py input.mp4 --top 5 --json     # JSON 输出
    python3 analyze.py input.mp4 --no-scenes        # 长视频跳过逐帧场景分析

注意：场景切换需要逐帧解码，1 小时以上的素材建议 --no-scenes。
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from array import array

SAMPLE_RATE = 8000  # 响度分析统一降采样到 8kHz 单声道，精度足够且解析快


def die(msg: str) -> None:
    print(f"Error: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def probe(path: str) -> dict:
    """时长、分辨率、帧率、是否有音轨。"""
    p = run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration:stream=codec_type,width,height,r_frame_rate",
        "-of", "json", path,
    ])
    if p.returncode != 0:
        die(f"ffprobe 失败：{p.stderr.decode(errors='replace').strip()[:300]}")
    data = json.loads(p.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    return {
        "duration": float(data.get("format", {}).get("duration") or 0),
        "width": video.get("width") if video else None,
        "height": video.get("height") if video else None,
        "fps": video.get("r_frame_rate") if video else None,
        "has_audio": audio is not None,
    }


def loudness_windows(path: str, window: float) -> list[dict]:
    """按窗口计算 RMS (dBFS)，解码在 ffmpeg 内完成，Python 只做分窗求和。"""
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1",
         "-ar", str(SAMPLE_RATE), "-f", "s16le", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        die(f"音频解码失败：{p.stderr.decode(errors='replace').strip()[:300]}")
    samples = array("h")
    samples.frombytes(p.stdout[: len(p.stdout) // 2 * 2])
    step = int(SAMPLE_RATE * window)
    if step <= 0 or len(samples) < step:
        return []
    windows = []
    for i in range(0, len(samples) - step + 1, step):
        acc = 0
        for x in samples[i:i + step]:
            acc += x * x
        rms = math.sqrt(acc / step)
        db = 20 * math.log10(rms / 32768.0) if rms > 0 else -120.0
        windows.append({
            "start": round(i / SAMPLE_RATE, 2),
            "end": round((i + step) / SAMPLE_RATE, 2),
            "rms_db": round(db, 1),
        })
    return windows


def top_peaks(windows: list[dict], top: int, floor_db: float) -> list[dict]:
    """取 top 个互不重叠的响度峰值窗口，低于 floor_db 的视为背景噪声不入选。"""
    candidates = sorted(
        (w for w in windows if w["rms_db"] > floor_db),
        key=lambda w: w["rms_db"], reverse=True)
    picked: list[dict] = []
    for w in candidates:
        if picked and w["start"] < picked[-1]["end"]:
            continue  # 与已选峰值重叠，跳过
        picked.append(w)
        if len(picked) >= top:
            break
    return sorted(picked, key=lambda w: w["start"])


def silences(path: str, noise_db: float, min_dur: float) -> list[dict]:
    """silencedetect 解析静音区间。"""
    p = subprocess.run(
        ["ffmpeg", "-v", "info", "-nostats", "-i", path,
         "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}",
         "-f", "null", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    text = p.stderr.decode(errors="replace")
    starts = [float(m) for m in re.findall(r"silence_start:\s*([\d.]+)", text)]
    ends = [float(m) for m in re.findall(r"silence_end:\s*([\d.]+)", text)]
    out = []
    for i, s in enumerate(starts):
        e = ends[i] if i < len(ends) else None
        out.append({"start": round(s, 2), "end": round(e, 2) if e else None})
    return out


def escape_filter_path(path: str) -> str:
    """路径放进 filtergraph 前转义 ffmpeg 元字符。"""
    return (path.replace("\\", "\\\\").replace("'", "\\'")
                .replace(":", "\\:").replace(",", "\\,"))


def scene_cuts(path: str, threshold: float) -> list[float]:
    """ffprobe 逐帧检测场景切换（select=gt(scene,T)），返回时间点。

    注意：需要解码全部视频帧，长视频较慢，可用 --no-scenes 跳过。
    """
    fg = f"movie={escape_filter_path(path)},select=gt(scene\\,{threshold})"
    p = run(["ffprobe", "-v", "error", "-f", "lavfi", fg,
             "-show_entries", "frame=pts_time", "-of", "csv=p=0"])
    if p.returncode != 0:
        die(f"场景检测失败：{p.stderr.decode(errors='replace').strip()[:300]}")
    times = []
    for line in p.stdout.decode(errors="replace").splitlines():
        line = line.strip()
        if line:
            try:
                times.append(round(float(line), 2))
            except ValueError:
                continue
    return times


def fmt_table(rows: list[dict], cols: list[str]) -> str:
    widths = {c: max(len(c), *(len(str(r.get(c, ""))) for r in rows)) if rows else len(c)
              for c in cols}
    head = "  ".join(c.ljust(widths[c]) for c in cols)
    body = ["  ".join(str(r.get(c, "")).ljust(widths[c]) for c in cols) for r in rows]
    return "\n".join([head] + body)


def main() -> None:
    ap = argparse.ArgumentParser(description="视频选段候选分析（响度峰值 / 静音段 / 场景切换）")
    ap.add_argument("video", help="视频文件路径")
    ap.add_argument("--top", type=int, default=10, help="响度峰值返回条数（默认 10）")
    ap.add_argument("--window", type=float, default=1.0, help="响度窗口长度秒（默认 1.0）")
    ap.add_argument("--silence-db", type=float, default=-30, help="静音判定阈值 dB（默认 -30）")
    ap.add_argument("--min-silence", type=float, default=0.5, help="最短静音时长秒（默认 0.5）")
    ap.add_argument("--scene-threshold", type=float, default=0.4, help="场景切换得分阈值（默认 0.4）")
    ap.add_argument("--peak-floor-db", type=float, default=-45,
                    help="峰值入选下限 dBFS（默认 -45，低于视为背景噪声）")
    ap.add_argument("--no-scenes", action="store_true", help="跳过逐帧场景分析（长视频提速）")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            die(f"未找到 {tool}，请先安装 ffmpeg（macOS: brew install ffmpeg）")

    info = probe(args.video)
    notes = []
    if info["has_audio"]:
        windows = loudness_windows(args.video, args.window)
        peaks = top_peaks(windows, args.top, args.peak_floor_db)
        sils = silences(args.video, args.silence_db, args.min_silence)
    else:
        windows, peaks, sils = [], [], []
        notes.append("无音轨：跳过响度与静音分析")
    if args.no_scenes:
        scenes = []
        notes.append("已跳过场景分析（--no-scenes）")
    else:
        scenes = scene_cuts(args.video, args.scene_threshold)

    result = {
        "video": args.video,
        "duration": round(info["duration"], 2),
        "width": info["width"], "height": info["height"], "fps": info["fps"],
        "has_audio": info["has_audio"],
        "loudness_top": peaks,
        "silences": sils,
        "scenes": scenes,
        "notes": notes,
    }
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"视频: {args.video}")
    print(f"时长: {result['duration']}s  画幅: {info['width']}x{info['height']}  "
          f"帧率: {info['fps']}  音轨: {'有' if info['has_audio'] else '无'}")
    for n in notes:
        print(f"注: {n}")
    if peaks:
        print(f"\n响度峰值 top {len(peaks)}（爆点候选，窗口 {args.window}s）")
        print(fmt_table(peaks, ["start", "end", "rms_db"]))
    if sils:
        print(f"\n静音段 {len(sils)} 处（花絮候选：停顿 / NG 交界）")
        print(fmt_table(sils, ["start", "end"]))
    if scenes:
        print(f"\n场景切换 {len(scenes)} 处（阈值 {args.scene_threshold}）")
        print("  " + "  ".join(str(t) for t in scenes))
    print("\n提示: 候选≠必选，结合内容语义（字幕/转写）复核后再定时间码。")


if __name__ == "__main__":
    main()
