"""切點間隔檢查：ffmpeg scene 偵測 → 列出相鄰切點 < 0.3 秒（閃到別的鏡頭／黑場）。python cuts.py long.mp4 [門檻=0.3] [scene=0.3]"""
import re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import FFMPEG

mp4 = sys.argv[1]
gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
th = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
r = subprocess.run([FFMPEG, "-hide_banner", "-i", mp4, "-vf", f"select='gt(scene,{th})',showinfo", "-an", "-f", "null", "-"],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
ts = [float(m.group(1)) for m in re.finditer(r"pts_time:([\d.]+)", r.stderr)]
print(f"切點 {len(ts)} 個")
for a, b in zip(ts, ts[1:]):
    if b - a < gap:
        print(f"  {int(a // 60)}:{a % 60:05.2f} → {int(b // 60)}:{b % 60:05.2f}  間隔 {b - a:.2f}s")
Path(mp4).with_name("cuts.txt").write_text("\n".join(f"{t:.3f}" for t in ts), encoding="utf-8")
