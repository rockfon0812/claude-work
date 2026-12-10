"""縮圖用：下載幾個短區段，抽全解析度格到 data/work/lolinight_w50/frames/（檔名＝集數_原片秒數.png）。"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from common import FFMPEG  # noqa: E402
from make_short import download  # noqa: E402

E71 = "https://www.youtube.com/watch?v=P6XNKpeJQvs"
E59 = "https://www.youtube.com/watch?v=ECnI3TT9jYA"
OUT = Path(__file__).resolve().parent / "frames"
OUT.mkdir(exist_ok=True)
JOBS = [(71, E71, 3004.0, 3012.0)]
for ep, url, s, e in JOBS:
    work = OUT / f"tmp_{ep}_{int(s)}"
    work.mkdir(exist_ok=True)
    src = download(url, work, (s, e), "src")
    t = 0.0
    while t < e - s:
        name = OUT / f"{ep}_{s + t:.1f}.png"
        subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1",
                        str(name)], check=False)
        t += 0.5
    print("done", ep, s, e, flush=True)
