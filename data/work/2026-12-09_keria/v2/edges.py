"""每個 v2 影片段抽第一格、最後一格（plan 的 start/end），檢查切點是否跨鏡頭。"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from common import FFMPEG
ROOT = Path(__file__).resolve().parents[4]
rows = set(sys.argv[2:])
p = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))[0]
ims = []
for k, s in enumerate(p["segments"]):
    if "熊博士自製" in s["credit"] or (rows and s["_row"] not in rows):
        continue
    for t, tag in ((s["start"] + 0.04, "首"), (s["end"] - 0.06, "尾")):
        out = Path(__file__).parent / "_e.png"
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(ROOT / s["url"]), "-frames:v", "1", "-vf", "scale=320:-2", str(out)])
        im = Image.open(out).convert("RGB"); ImageDraw.Draw(im).text((6, 6), f"#{k} {s['_row']} {tag}", fill="yellow"); ims.append(im)
w, h = ims[0].size; cols = 6
S = Image.new("RGB", (w * cols, h * ((len(ims) + cols - 1) // cols)))
for i, im in enumerate(ims): S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(Path(__file__).parent / "edges.jpg", quality=85); print(len(ims))
