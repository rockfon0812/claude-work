import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

src = r"d:\Projects\lol-shorts-agent\data\work\idea5zqo020.mp4"
out_dir = Path(r"d:\Projects\lol-shorts-agent\data\work\idea5zqo020_frames")
out_dir.mkdir(parents=True, exist_ok=True)

for label, t0, t1 in [("IZAKAYA", 1109, 1141), ("KITCHEN_STEAK", 612, 631), ("KITCHEN_1K", 564, 613)]:
    r = subprocess.run(
        [FFMPEG, "-ss", str(t0), "-t", str(t1 - t0), "-i", src, "-vf", "select='gt(scene,0.28)',showinfo", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    pts = [round(t0 + float(m), 2) for m in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    print(f"{label} ({t0}-{t1}): {pts}")


def fast_1s(t0, t1, name):
    dur = t1 - t0
    n = int(dur) + 1
    cols = 5
    rows = (n + cols - 1) // cols
    tw, th = 384, 216
    tmp = out_dir / f"{name}_raw.jpg"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-ss", str(t0), "-t", str(dur), "-i", src,
                    "-vf", f"fps=1,scale={tw}:{th},tile={cols}x{rows}", "-frames:v", "1", str(tmp)], check=True)
    im = Image.open(tmp)
    draw = ImageDraw.Draw(im)
    for i in range(n):
        t = t0 + i
        x, y = (i % cols) * tw, (i // cols) * th
        draw.rectangle([x, y, x + 95, y + 22], fill=(0, 0, 0))
        draw.text((x + 4, y + 3), f"{t:.0f}s", fill=(255, 255, 0))
    im.save(out_dir / f"{name}.jpg", quality=88)
    tmp.unlink(missing_ok=True)
    print("OK:", name)


fast_1s(1109, 1141, "s2_izakaya_1109_1141")
fast_1s(612, 631, "s2_steak_612_631")
fast_1s(564, 613, "s3_kitchen_564_613")
