"""算圖後：音軌做 4 倍取樣真峰值限幅（畫面直接複製），量 I／TP／LRA，並列出每個預錄段的短期響度（S）中位數。
用法：python post.py <long.mp4> <輸出.mp4>
"""
import json
import re
import statistics
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from common import FFMPEG  # noqa: E402

src, dst = sys.argv[1], sys.argv[2]
subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", src, "-map", "0", "-c:v", "copy", "-af",
                "afade=t=in:d=0.03,aresample=192000,alimiter=limit=0.80:level=false:attack=1:release=50,aresample=48000",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", dst], check=True)
r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", dst, "-af", "ebur128=peak=true", "-f", "null", "-"],
                   capture_output=True)
err = r.stderr.decode("utf-8", "replace")
summ = err[err.rfind("Summary:"):]
for k in ("I:", "LRA:", "Peak:"):
    m = re.search(rf"{k}\s+(-?[\d.]+)", summ)
    print(k, m[1] if m else "?")
S = [(float(m[1]), float(m[2])) for m in re.finditer(r"t:\s*([\d.]+).*?S:\s*(-?[\d.]+)", err)]
plan = json.loads((ROOT / "data/plans/2026-12-05_lolinight-long.json").read_text(encoding="utf-8"))[0]
t = 0.0
print("預錄段短期響度（S 中位數，只算 S > -40 的格）：")
for k, sg in enumerate(plan["segments"]):
    L = round((sg["end"] - sg["start"]) * 30) / 30
    if sg.get("cover_subs") and not sg.get("mute"):
        vals = [v for tt, v in S if t + 3 <= tt < t + L and v > -40]
        if vals:
            print(f"  seg {k:2d} {int(t // 60)}:{t % 60:04.1f}  S 中位數 {statistics.median(vals):6.1f}  最低 {min(vals):6.1f}")
    t += L
