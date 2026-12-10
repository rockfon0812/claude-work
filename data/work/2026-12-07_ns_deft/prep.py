import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, r"d:\Projects\lol-shorts-agent\tools")
from common import FFMPEG

W = Path(r"d:\Projects\lol-shorts-agent\data\work")
out_dir = W / "2026-12-07_ns_deft"
out_dir.mkdir(parents=True, exist_ok=True)

print("FILES:", [p.name for p in W.glob("hTlxO8fb_gU*")])
src = W / "hTlxO8fb_gU.mp4"
if not src.exists():
    v = next(W.glob("hTlxO8fb_gU.f*.mp4"), None)
    a = next(W.glob("hTlxO8fb_gU.f*.m4a"), None)
    if v and a:
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(v), "-i", str(a), "-c", "copy", str(src)], check=True)
        v.unlink()
        a.unlink()
        print("MERGED:", src.stat().st_size)

# Parse official zh & en json3 subtitles
for lang in ("zh", "en", "ko"):
    p = W / f"hTlxO8fb_gU.{lang}.json3"
    if not p.exists():
        print(f"MISSING {lang}")
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    lines = []
    for ev in d.get("events", []):
        segs = ev.get("segs")
        if not segs:
            continue
        txt = "".join(s.get("utf8", "") for s in segs).replace("\n", " ").strip()
        if not txt:
            continue
        t0 = ev.get("tStartMs", 0) / 1000.0
        dur = ev.get("dDurationMs", 0) / 1000.0
        lines.append(f"{t0:6.2f} -> {t0+dur:6.2f} ({int(t0)//60:02d}:{int(t0)%60:02d}) | {txt}")
    (out_dir / f"subs_{lang}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"PARSED {lang}: {len(lines)} lines")

# Overview contact sheet every 10s (0..495 -> 50 frames, 5x10)
tmp = out_dir / "ov_raw.jpg"
subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(src), "-vf", "fps=1/10,scale=384:216,tile=5x10", "-frames:v", "1", str(tmp)], check=True)
im = Image.open(tmp)
draw = ImageDraw.Draw(im)
for i in range(50):
    t = i * 10 + 5
    x, y = (i % 5) * 384, (i // 5) * 216
    draw.rectangle([x, y, x + 115, y + 24], fill=(0, 0, 0))
    draw.text((x + 5, y + 4), f"{t}s ({t//60:02d}:{t%60:02d})", fill=(255, 255, 0))
im.save(out_dir / "overview.jpg", quality=88)
tmp.unlink(missing_ok=True)
print("OVERVIEW_OK")
