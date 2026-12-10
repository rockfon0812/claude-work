"""本機片段抽格：python grid.py <src名> <起(原片秒)> <訖> <間隔> <out.jpg> [寬]  每格左上角印原片秒數"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from common import FFMPEG
sys.path.insert(0, str(Path(__file__).resolve().parent))
from build import SRCS, SRC
name, a, b, step, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
w = int(sys.argv[6]) if len(sys.argv) > 6 else 480
base = SRCS[name][1]; ims = []; t = a
tmp = Path(out).with_suffix(".tmp.png")
while t <= b + 1e-6:
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t-base:.3f}", "-i", str(SRC / f"{name}.mp4"), "-frames:v", "1", "-vf", f"scale={w}:-2", str(tmp)], check=True)
    im = Image.open(tmp).convert("RGB"); ImageDraw.Draw(im).text((6, 6), f"{t:.1f}", fill="yellow"); ims.append(im); t += step
cols = 4; hh = ims[0].height
sh = Image.new("RGB", (cols * w, ((len(ims) + cols - 1) // cols) * hh))
for k, im in enumerate(ims): sh.paste(im, ((k % cols) * w, (k // cols) * hh))
sh.save(out, quality=85); tmp.unlink(missing_ok=True); print(out, len(ims))
