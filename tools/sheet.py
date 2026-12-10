"""成品縮圖表：每隔 N 秒抽一格，排成一張大圖，用來檢查跳字、字幕、大標的位置（有沒有蓋到臉、被裁掉）。

用法： python tools/sheet.py <short.mp4> [--every 1] [--cols 8] [--width 180]
輸出： 和影片同一個資料夾的 sheet.jpg（每格左上角印成品秒數）
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from common import FFMPEG
from make_short import probe, run_ff


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--every", type=float, default=1.0)
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--width", type=int, default=180)
    args = ap.parse_args()
    src = Path(args.file).resolve()
    total = probe(src)["duration"]
    n = int(total // args.every) + 1
    rows = (n + args.cols - 1) // args.cols
    out = src.with_name("sheet.jpg")
    font = "C\\:/Windows/Fonts/arial.ttf"
    vf = (f"fps=1/{args.every},scale={args.width}:-2,"
          f"drawtext=fontfile='{font}':text='%{{pts\\:gmtime\\:0\\:%M\\\\\\:%S}}':x=4:y=4:fontsize=18:"
          f"fontcolor=yellow:box=1:boxcolor=black@0.6,"
          f"tile={args.cols}x{rows}:padding=4:color=white")
    run_ff(["-i", str(src), "-vf", vf, "-frames:v", "1", "-q:v", "4", "-y", str(out)], src.parent, "縮圖表")
    print(f"{out}（{n} 格，每 {args.every:g} 秒一格）")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
