"""本機原片抽格成網格（左上標原片秒數）。用法：grid.py <影片> <起> <訖> <每幾秒> <輸出.jpg> [欄數]"""
import subprocess, sys
from pathlib import Path
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

FF = imageio_ffmpeg.get_ffmpeg_exe()
src, a, b, step, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
cols = int(sys.argv[6]) if len(sys.argv) > 6 else 4
tw = 480
frames = []
t = a
while t <= b + 1e-6:
    r = subprocess.run([FF, "-v", "error", "-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-vf", f"scale={tw}:-2",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    if r.stdout:
        import io
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 26)
        d.rectangle([0, 0, 110, 32], fill=(0, 0, 0))
        d.text((4, 2), f"{t:.2f}", fill=(255, 255, 0), font=f)
        frames.append(im)
    t += step
if not frames:
    raise SystemExit("no frames")
w, h = frames[0].size
rows = (len(frames) + cols - 1) // cols
g = Image.new("RGB", (w * cols, h * rows), (30, 30, 30))
for i, im in enumerate(frames):
    g.paste(im, ((i % cols) * w, (i // cols) * h))
g.save(out, quality=85)
print(out, len(frames))
