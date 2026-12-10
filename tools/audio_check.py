"""成品聲音檢查：每 0.25 秒量一次音量，找出「整段無聲」與「配樂太小」的地方。

用法： python tools/audio_check.py <成品 short.mp4> [--step 0.25]
輸出： 音量曲線摘要（每秒一格的長條圖），以及
       - 死寂段：連續 0.75 秒以上低於 -50 dB（配樂消失、片段之間斷音）
       - 片尾 2 秒的音量（結尾是否突然沒聲音）
旁白與配樂的相對大小請搭配 listen.py --file 的旁白時間一起看：旁白之間的空檔應該在 -35～-20 dB（配樂聽得到）。
"""
from __future__ import annotations

import argparse
import math
import struct
import subprocess
import sys
from pathlib import Path

from common import FFMPEG

RATE = 16000


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--step", type=float, default=0.25)
    args = ap.parse_args()
    src = Path(args.file).resolve()
    if not src.exists():
        raise SystemExit(f"找不到檔案：{src}")
    raw = subprocess.run([str(FFMPEG), "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(RATE),
                          "-f", "s16le", "-"], capture_output=True).stdout
    samples = struct.unpack(f"<{len(raw) // 2}h", raw[: len(raw) // 2 * 2])
    n = int(RATE * args.step)
    levels = []
    for i in range(0, len(samples), n):
        chunk = samples[i:i + n]
        if not chunk:
            break
        rms = math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768
        levels.append(20 * math.log10(rms) if rms > 0 else -120.0)
    total = len(levels) * args.step
    print(f"{src.name}：{total:.1f} 秒")

    per_sec = max(1, round(1 / args.step))
    print("每秒平均音量（每個 # 約 3 dB，從 -60 dB 起算）：")
    for k in range(0, len(levels), per_sec):
        seg = levels[k:k + per_sec]
        avg = 10 * math.log10(sum(10 ** (v / 10) for v in seg) / len(seg))
        bar = "#" * max(0, int((avg + 60) / 3))
        print(f"  {k * args.step:5.1f}s {avg:6.1f} dB {bar}")

    dead, start = [], None
    for k, v in enumerate(levels + [0.0]):
        if v < -50 and start is None:
            start = k
        elif v >= -50 and start is not None:
            if (k - start) * args.step >= 0.75:
                dead.append((start * args.step, k * args.step))
            start = None
    if dead:
        print("死寂段（低於 -50 dB 超過 0.75 秒）：")
        for a, b in dead:
            print(f"  {a:5.2f}–{b:5.2f} 秒")
    else:
        print("沒有死寂段。")
    tail = levels[-int(2 / args.step):]
    print(f"片尾 2 秒平均 {10 * math.log10(sum(10 ** (v / 10) for v in tail) / len(tail)):.1f} dB")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
