import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

src = r"d:\Projects\lol-shorts-agent\data\work\hTlxO8fb_gU.mp4"
out = Path(r"d:\Projects\lol-shorts-agent\data\work\2026-12-07_ns_deft")

# Audio loudness check
r = subprocess.run([FFMPEG, "-ss", "130", "-t", "34", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
print("AUDIO:", [l.strip() for l in r.stderr.splitlines()[-15:] if any(k in l for k in ("I:", "LRA:", "Peak:"))])

# Scene cuts
for label, t0, t1 in [("TFT", 52, 79), ("ROA_SAMSUNG", 129, 165)]:
    r = subprocess.run([FFMPEG, "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-"], capture_output=True, text=True)
    pts = [round(t0 + float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    print(f"{label} ({t0}-{t1}): {pts}")


def fast_1s(t0, t1, name):
    dur = t1 - t0
    n = int(dur) + 1
    cols = 5
    rows = (n + cols - 1) // cols
    tw, th = 384, 216
    tmp = out / f"{name}_raw.jpg"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src,
                    "-vf", f"fps=1,scale={tw}:{th},tile={cols}x{rows}", "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp)
    draw = ImageDraw.Draw(im)
    for i in range(n):
        t = t0 + i
        x, y = (i % cols) * tw, (i // cols) * th
        draw.rectangle([x, y, x + 90, y + 22], fill=(0, 0, 0))
        draw.text((x + 4, y + 3), f"{t:.0f}s", fill=(255, 255, 0))
    im.save(out / f"{name}.jpg", quality=88)
    tmp.unlink(missing_ok=True)
    print("OK:", name)


fast_1s(52, 79, "s_tft_52_79")
fast_1s(129, 165, "s_roa_129_165")
