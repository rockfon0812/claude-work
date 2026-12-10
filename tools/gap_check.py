"""接點斷音檢查：找出成品裡「完全無聲（數位靜音）」的極短空洞，這種洞在 ASMR、原音片戴耳機會聽到「喀」一聲。

用法： python tools/gap_check.py <short.mp4> [--min-ms 5]
輸出： 每個連續數位靜音（樣本值幾乎為 0）超過 min-ms 毫秒的位置與長度。片頭片尾的淡入淡出不算。
"""
from __future__ import annotations

import argparse
import array
import subprocess
import sys
from pathlib import Path

from common import FFMPEG

RATE = 48000


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--min-ms", type=float, default=5.0)
    args = ap.parse_args()
    src = Path(args.file).resolve()
    raw = subprocess.run([str(FFMPEG), "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(RATE),
                          "-f", "s16le", "-"], capture_output=True).stdout
    pcm = array.array("h")
    pcm.frombytes(raw[: len(raw) // 2 * 2])
    total = len(pcm) / RATE
    need = int(RATE * args.min_ms / 1000)
    gaps, run, start = [], 0, 0
    for i, v in enumerate(pcm):
        if -2 <= v <= 2:
            if run == 0:
                start = i
            run += 1
        else:
            if run >= need:
                gaps.append((start / RATE, run / RATE * 1000))
            run = 0
    if run >= need:
        gaps.append((start / RATE, run / RATE * 1000))
    gaps = [(t, ms) for t, ms in gaps if 0.3 < t < total - 1.5]   # 去掉片頭片尾
    print(f"{src.name}：{total:.1f} 秒，數位靜音空洞（≥{args.min_ms:g} 毫秒）{len(gaps)} 個")
    for t, ms in gaps:
        print(f"  {t:6.2f} 秒  {ms:5.1f} 毫秒")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
